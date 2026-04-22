import sys
from PyQt6.QtWidgets import (
    QApplication,
    QMainWindow,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QMessageBox,
    QPushButton,
)
from PyQt6.QtCore import Qt, QThreadPool

from core.utils import load_plugins
from core.settings import SettingsManager
from core.dns import DNSTools
from data.database import DatabaseManager
from data.export import ExportManager
from data.models import ScanResult
from workers.scan_worker import ScanWorker
from workers.sniffer_worker import SnifferWorker
from workers.signal_bus import SignalBus
from gui.pages.dashboard import DashboardPage
from gui.pages.scan import ScanPage
from gui.pages.results import ResultsPage
from gui.pages.settings import SettingsPage
from gui.pages.dns import DNSPage
from gui.pages.sniffer import SnifferPage
from gui.pages.history import HistoryPage


class SidebarButton(QPushButton):
    def __init__(self, text):
        super().__init__(text)
        self.setFixedHeight(50)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setStyleSheet("""
            QPushButton {
                background-color: #1e1e2f;
                color: white;
                border: none;
                padding-left: 20px;
                text-align: left;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #2f2f45;
            }
            QPushButton:checked {
                background-color: #3b82f6;
            }
        """)
        self.setCheckable(True)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("ReconSuite")
        self.resize(1400, 800)

        self.signal_bus = SignalBus()
        self.thread_pool = QThreadPool.globalInstance()
        self.settings_manager = SettingsManager()
        self.database_manager = DatabaseManager()
        
        self.scan_count = 0
        self.open_ports = 0
        self.scan_results = []
        self.current_target = None
        self.current_port_range = None
        self.plugins = load_plugins()

        self.setup_ui()
        self.setup_signals()

    def setup_ui(self):
        main_widget = QWidget()
        self.setCentralWidget(main_widget)

        main_layout = QHBoxLayout()
        main_widget.setLayout(main_layout)

        self.sidebar = QVBoxLayout()
        self.sidebar.setSpacing(10)

        self.btn_dashboard = SidebarButton("Dashboard")
        self.btn_scan = SidebarButton("Scan")
        self.btn_results = SidebarButton("Results")
        self.btn_dns = SidebarButton("DNS Tools")
        self.btn_sniffer = SidebarButton("Sniffer")
        self.btn_history = SidebarButton("History")
        self.btn_settings = SidebarButton("Settings")

        self.buttons = [
            self.btn_dashboard,
            self.btn_scan,
            self.btn_results,
            self.btn_dns,
            self.btn_sniffer,
            self.btn_history,
            self.btn_settings,
        ]

        for btn in self.buttons:
            self.sidebar.addWidget(btn)

        self.sidebar.addStretch()

        sidebar_widget = QWidget()
        sidebar_widget.setLayout(self.sidebar)
        sidebar_widget.setFixedWidth(200)
        sidebar_widget.setStyleSheet("background-color: #111827;")

        self.dashboard_page = DashboardPage()
        self.scan_page = ScanPage()
        self.results_page = ResultsPage()
        self.dns_page = DNSPage()
        self.sniffer_page = SnifferPage()
        self.history_page = HistoryPage()
        self.settings_page = SettingsPage()

        self.settings_page.load_settings(self.settings_manager.settings)

        self.page_container = QWidget()
        page_layout = QVBoxLayout()
        self.page_container.setLayout(page_layout)
        page_layout.addWidget(self.dashboard_page)
        page_layout.addWidget(self.scan_page)
        page_layout.addWidget(self.results_page)
        page_layout.addWidget(self.dns_page)
        page_layout.addWidget(self.sniffer_page)
        page_layout.addWidget(self.history_page)
        page_layout.addWidget(self.settings_page)

        main_layout.addWidget(sidebar_widget)
        main_layout.addWidget(self.page_container)

        self.switch_page(0)
        self.load_history()
        self.apply_theme()

    def setup_signals(self):
        self.btn_dashboard.clicked.connect(lambda: self.switch_page(0))
        self.btn_scan.clicked.connect(lambda: self.switch_page(1))
        self.btn_results.clicked.connect(lambda: self.switch_page(2))
        self.btn_dns.clicked.connect(lambda: self.switch_page(3))
        self.btn_sniffer.clicked.connect(lambda: self.switch_page(4))
        self.btn_history.clicked.connect(lambda: self.switch_page(5))
        self.btn_settings.clicked.connect(lambda: self.switch_page(6))

        self.scan_page.scan_requested.connect(self.start_scan)
        self.results_page.export_requested.connect(self.handle_export)
        self.results_page.save_scan_requested.connect(self.handle_save_scan)
        self.dns_page.dns_lookup_requested.connect(self.handle_dns_lookup)
        self.sniffer_page.sniff_requested.connect(self.handle_sniff)
        self.history_page.load_scan_requested.connect(self.handle_load_scan)
        self.history_page.delete_scan_requested.connect(self.handle_delete_scan)
        self.settings_page.settings_changed.connect(self.handle_settings_changed)

        self.signal_bus.open_port.connect(self.handle_open_port)
        self.signal_bus.closed_port.connect(self.handle_closed_port)
        self.signal_bus.port_scanned.connect(self.handle_port_scanned)
        self.signal_bus.progress.connect(self.handle_progress)
        self.signal_bus.scan_finished.connect(self.handle_scan_finished)
        self.signal_bus.log.connect(self.handle_log)
        self.signal_bus.error.connect(self.handle_error)
        self.signal_bus.plugin_result.connect(self.handle_plugin_result)
        self.signal_bus.packet_captured.connect(self.handle_packet_captured)
        self.signal_bus.sniffer_finished.connect(self.handle_sniffer_finished)

    def switch_page(self, index):
        pages = [
            self.dashboard_page,
            self.scan_page,
            self.results_page,
            self.dns_page,
            self.sniffer_page,
            self.history_page,
            self.settings_page,
        ]
        for i, page in enumerate(pages):
            page.setVisible(i == index)

        for i, btn in enumerate(self.buttons):
            btn.setChecked(i == index)

    def start_scan(self, target: str, port_range: str, mode: str):
        if not target or not port_range:
            QMessageBox.warning(self, "Validation Error", "Target and port range are required.")
            return

        self.current_target = target
        self.current_port_range = port_range
        self.scan_results.clear()
        self.results_page.clear_results()
        self.scan_page.set_controls_enabled(False)
        self.scan_page.reset()
        self.open_ports = 0

        settings = self.settings_manager.settings
        worker = ScanWorker(
            target=target,
            port_range=port_range,
            signals=self.signal_bus,
            plugin_functions=self.plugins,
            timeout=settings.get("timeout", 2.0),
            scan_mode=mode,
            thread_count=settings.get("threads", 32),
        )
        self.thread_pool.start(worker)
        self.switch_page(1)

    def handle_open_port(self, result: dict):
        self.open_ports += 1
        self.results_page.add_result(result)
        self.scan_results.append(ScanResult(**result))

    def handle_closed_port(self, result: dict):
        self.results_page.add_result(result)
        self.scan_results.append(ScanResult(**result))

    def handle_port_scanned(self, result: dict):
        self.scan_page.append_console(f"Scanned {result['port']}: {result['status']}")

    def handle_progress(self, current: int, total: int):
        self.scan_page.set_progress(current, total)

    def handle_scan_finished(self, target: str):
        self.scan_count += 1
        self.dashboard_page.refresh()
        self.scan_page.append_console("Scan complete.")
        self.scan_page.set_controls_enabled(True)
        self.switch_page(2)

    def handle_log(self, message: str):
        self.scan_page.append_console(message)

    def handle_error(self, message: str):
        QMessageBox.critical(self, "Scan Error", message)
        self.scan_page.append_console(f"Error: {message}")
        self.scan_page.set_controls_enabled(True)

    def handle_plugin_result(self, result: dict):
        plugin_name = result.get("plugin", "Unknown plugin")
        self.scan_page.append_console(f"[{plugin_name}] {result.get('result')}")

    def handle_export(self, format_type: str):
        if not self.scan_results:
            QMessageBox.warning(self, "Export Error", "No scan results to export.")
            return
        
        try:
            if format_type == "json":
                path = ExportManager.export_json(self.current_target, self.current_port_range, self.scan_results)
            elif format_type == "html":
                path = ExportManager.export_html(self.current_target, self.current_port_range, self.scan_results)
            elif format_type == "pdf":
                path = ExportManager.export_pdf(self.current_target, self.current_port_range, self.scan_results)
            else:
                return
            
            QMessageBox.information(self, "Export Successful", f"Exported to: {path}")
        except Exception as exc:
            QMessageBox.critical(self, "Export Error", str(exc))

    def handle_save_scan(self):
        if not self.scan_results or not self.current_target:
            QMessageBox.warning(self, "Save Error", "No scan results to save.")
            return
        
        try:
            scan_id = self.database_manager.save_scan(
                self.current_target,
                self.current_port_range,
                self.scan_results,
                notes="Auto-saved from UI"
            )
            QMessageBox.information(self, "Save Successful", f"Scan saved with ID: {scan_id}")
            self.load_history()
        except Exception as exc:
            QMessageBox.critical(self, "Save Error", str(exc))

    def handle_dns_lookup(self, hostname: str, lookup_type: str):
        self.dns_page.clear_output()
        
        try:
            if lookup_type == "A Record":
                result = DNSTools.get_a_record(hostname)
                self.dns_page.append_output(f"A Record: {result or 'Not found'}")
            elif lookup_type == "MX Records":
                results = DNSTools.get_mx_records(hostname)
                if results:
                    for mx in results:
                        self.dns_page.append_output(f"MX {mx['priority']}: {mx['exchange']}")
                else:
                    self.dns_page.append_output("No MX records found")
            elif lookup_type == "TXT Records":
                results = DNSTools.get_txt_records(hostname)
                if results:
                    for txt in results:
                        self.dns_page.append_output(f"TXT: {txt}")
                else:
                    self.dns_page.append_output("No TXT records found")
            elif lookup_type == "Reverse Lookup":
                result = DNSTools.reverse_lookup(hostname)
                self.dns_page.append_output(f"Reverse: {result or 'Not found'}")
            elif lookup_type == "Full Info":
                info = DNSTools.get_dns_info(hostname)
                self.dns_page.append_output(f"Hostname: {info['hostname']}")
                self.dns_page.append_output(f"A Record: {info['a_record']}")
                self.dns_page.append_output(f"Reverse: {info['reverse']}")
                self.dns_page.append_output(f"MX Records: {len(info['mx_records'])}")
                self.dns_page.append_output(f"TXT Records: {len(info['txt_records'])}")
            elif lookup_type == "Subdomain Enum":
                results = DNSTools.enumerate_subdomains_simple(hostname)
                if results:
                    for sub in results:
                        self.dns_page.append_output(f"{sub['subdomain']}: {sub['ip']}")
                else:
                    self.dns_page.append_output("No subdomains found")
        except Exception as exc:
            self.dns_page.append_output(f"Error: {str(exc)}")

    def handle_sniff(self, packet_count: int, filters: dict):
        self.sniffer_page.clear_packets()
        worker = SnifferWorker(self.signal_bus, packet_count=packet_count, filters=filters)
        self.thread_pool.start(worker)

    def handle_packet_captured(self, packet_info: dict):
        self.sniffer_page.add_packet(packet_info)

    def handle_sniffer_finished(self, packets: list):
        self.signal_bus.log.emit(f"Packet capture complete. Captured {len(packets)} packets.")

    def load_history(self):
        try:
            scans = self.database_manager.list_scans(limit=50)
            self.history_page.populate_history(scans)
        except Exception as exc:
            pass

    def handle_load_scan(self, scan_id: int):
        try:
            scan = self.database_manager.load_scan(scan_id)
            if scan:
                self.current_target = scan["target"]
                self.current_port_range = scan["port_range"]
                self.scan_results = [ScanResult(**r) for r in scan["results"]]
                self.results_page.clear_results()
                for result in self.scan_results:
                    self.results_page.add_result(result.__dict__)
                self.switch_page(2)
                QMessageBox.information(self, "Loaded", f"Loaded scan for {scan['target']}")
        except Exception as exc:
            QMessageBox.critical(self, "Load Error", str(exc))

    def handle_delete_scan(self, scan_id: int):
        reply = QMessageBox.question(self, "Delete Scan", "Are you sure?")
        if reply == QMessageBox.StandardButton.Yes:
            try:
                self.database_manager.delete_scan(scan_id)
                self.load_history()
                QMessageBox.information(self, "Deleted", "Scan deleted successfully")
            except Exception as exc:
                QMessageBox.critical(self, "Delete Error", str(exc))

    def handle_settings_changed(self, settings: dict):
        self.settings_manager.update(settings)
        QMessageBox.information(self, "Settings Saved", "Settings have been saved.")

    def apply_theme(self):
        self.setStyleSheet("""
            QMainWindow {
                background-color: #0f172a;
                color: white;
            }
            QLabel {
                color: white;
            }
            QLineEdit, QTextEdit, QTableWidget {
                background-color: #1e293b;
                color: white;
                border: 1px solid #334155;
                padding: 8px;
                border-radius: 6px;
            }
            QPushButton {
                background-color: #2563eb;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 10px;
            }
            QPushButton:hover {
                background-color: #1d4ed8;
            }
        """)


if __name__ == "__main__":
    app = QApplication(sys.argv)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())