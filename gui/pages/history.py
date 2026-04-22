from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QPushButton,
)
from PyQt6.QtCore import pyqtSignal


class HistoryPage(QWidget):
    load_scan_requested = pyqtSignal(int)
    compare_scans_requested = pyqtSignal(int, int)
    delete_scan_requested = pyqtSignal(int)

    def __init__(self):
        super().__init__()

        self.history_table = QTableWidget()
        self.history_table.setColumnCount(4)
        self.history_table.setHorizontalHeaderLabels(["ID", "Target", "Port Range", "Date"])

        self.load_button = QPushButton("Load Scan")
        self.load_button.setFixedHeight(40)

        self.compare_button = QPushButton("Compare (2 Scans)")
        self.compare_button.setFixedHeight(40)

        self.delete_button = QPushButton("Delete Scan")
        self.delete_button.setFixedHeight(40)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Scan History", styleSheet="font-size: 18px; font-weight: bold;"))
        layout.addWidget(self.history_table)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.load_button)
        button_layout.addWidget(self.compare_button)
        button_layout.addWidget(self.delete_button)
        button_layout.addStretch()

        layout.addLayout(button_layout)
        self.setLayout(layout)

        self.load_button.clicked.connect(self.on_load_clicked)
        self.compare_button.clicked.connect(self.on_compare_clicked)
        self.delete_button.clicked.connect(self.on_delete_clicked)

    def populate_history(self, scans: list):
        self.history_table.setRowCount(0)
        for scan in scans:
            row = self.history_table.rowCount()
            self.history_table.insertRow(row)
            
            self.history_table.setItem(row, 0, QTableWidgetItem(str(scan["id"])))
            self.history_table.setItem(row, 1, QTableWidgetItem(scan["target"]))
            self.history_table.setItem(row, 2, QTableWidgetItem(scan.get("port_range", "")))
            self.history_table.setItem(row, 3, QTableWidgetItem(scan.get("created_at", "")))

    def get_selected_scan_id(self) -> int | None:
        current_row = self.history_table.currentRow()
        if current_row >= 0:
            try:
                return int(self.history_table.item(current_row, 0).text())
            except (ValueError, AttributeError):
                pass
        return None

    def on_load_clicked(self):
        scan_id = self.get_selected_scan_id()
        if scan_id:
            self.load_scan_requested.emit(scan_id)

    def on_compare_clicked(self):
        pass

    def on_delete_clicked(self):
        scan_id = self.get_selected_scan_id()
        if scan_id:
            self.delete_scan_requested.emit(scan_id)
