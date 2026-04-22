from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QFrame, QListWidget, QListWidgetItem
)
from PyQt6.QtGui import QFont
from PyQt6.QtCore import Qt, pyqtSignal

from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure


# ========================
# Stat Card Widget
# ========================
class StatCard(QFrame):
    def __init__(self, title, value):
        super().__init__()

        self.setFixedHeight(100)
        self.setStyleSheet("""
            QFrame {
                background-color: #1e293b;
                border-radius: 10px;
            }
        """)

        layout = QVBoxLayout()

        self.title = QLabel(title)
        self.title.setStyleSheet("color: #94a3b8; font-size: 12px;")

        self.value = QLabel(str(value))
        self.value.setFont(QFont("Arial", 20, QFont.Weight.Bold))
        self.value.setStyleSheet("color: white;")

        layout.addWidget(self.title)
        layout.addWidget(self.value)

        self.setLayout(layout)

    def update_value(self, value):
        self.value.setText(str(value))


# ========================
# Dashboard Page
# ========================
class DashboardPage(QWidget):
    # Signal to notify main window when user clicks a scan
    scan_selected = pyqtSignal(int)

    def __init__(self, db=None):
        super().__init__()

        self.db = db

        main_layout = QVBoxLayout()

        # Title
        title = QLabel("Dashboard")
        title.setFont(QFont("Arial", 22, QFont.Weight.Bold))

        # ========================
        # Stat Cards
        # ========================
        cards_layout = QHBoxLayout()

        self.total_scans_card = StatCard("Total Scans", 0)
        self.open_ports_card = StatCard("Open Ports", 0)
        self.targets_card = StatCard("Targets", 0)

        cards_layout.addWidget(self.total_scans_card)
        cards_layout.addWidget(self.open_ports_card)
        cards_layout.addWidget(self.targets_card)

        # ========================
        # Chart
        # ========================
        self.figure = Figure(facecolor="#0f172a")
        self.canvas = FigureCanvas(self.figure)

        # ========================
        # Recent Scans List
        # ========================
        recent_label = QLabel("Recent Scans")
        recent_label.setFont(QFont("Arial", 16))

        self.recent_list = QListWidget()
        self.recent_list.setStyleSheet("""
            QListWidget {
                background-color: #1e293b;
                border-radius: 8px;
                padding: 5px;
                color: white;
            }
        """)

        self.recent_list.itemClicked.connect(self.on_scan_clicked)

        # ========================
        # Layout Assembly
        # ========================
        main_layout.addWidget(title)
        main_layout.addLayout(cards_layout)
        main_layout.addSpacing(15)
        main_layout.addWidget(self.canvas)
        main_layout.addSpacing(15)
        main_layout.addWidget(recent_label)
        main_layout.addWidget(self.recent_list)

        self.setLayout(main_layout)

    # ========================
    # Refresh Dashboard Data
    # ========================
    def refresh(self):
        if not self.db:
            return

        scans = self.db.get_all_scans()

        # Total scans
        self.total_scans_card.update_value(len(scans))

        # Unique targets
        targets = {s[1] for s in scans}
        self.targets_card.update_value(len(targets))

        # Total open ports
        total_open = 0
        port_frequency = {}

        for scan in scans:
            scan_id = scan[0]
            open_ports = self.db.get_open_ports(scan_id)

            total_open += len(open_ports)

            for p in open_ports:
                port_frequency[p] = port_frequency.get(p, 0) + 1

        self.open_ports_card.update_value(total_open)

        # Update chart
        self.update_chart(port_frequency)

        # Update recent scans list
        self.recent_list.clear()

        for scan in scans[:10]:
            scan_id, target, scan_type, timestamp = scan

            item = QListWidgetItem(f"{target} | {scan_type} | {timestamp}")
            item.setData(Qt.ItemDataRole.UserRole, scan_id)

            self.recent_list.addItem(item)

    # ========================
    # Chart Rendering
    # ========================
    def update_chart(self, port_frequency):
        self.figure.clear()

        ax = self.figure.add_subplot(111)

        if port_frequency:
            ports = list(port_frequency.keys())
            counts = list(port_frequency.values())

            ax.bar(ports, counts)

        ax.set_title("Open Ports Distribution", color="white")

        ax.set_facecolor("#0f172a")
        self.figure.set_facecolor("#0f172a")

        ax.tick_params(colors="white")
        ax.spines["bottom"].set_color("white")
        ax.spines["left"].set_color("white")

        self.canvas.draw()

    # ========================
    # Handle Click on Scan
    # ========================
    def on_scan_clicked(self, item):
        scan_id = item.data(Qt.ItemDataRole.UserRole)
        self.scan_selected.emit(scan_id)