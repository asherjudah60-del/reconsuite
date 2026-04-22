from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QVBoxLayout,
    QHBoxLayout,
    QTableWidget,
    QTableWidgetItem,
    QHeaderView,
    QPushButton,
)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import pyqtSignal


class ResultsPage(QWidget):
    export_requested = pyqtSignal(str)
    save_scan_requested = pyqtSignal()

    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()

        title = QLabel("Scan Results")
        title.setStyleSheet("font-size: 20px; font-weight: bold;")

        self.table = QTableWidget()
        self.table.setColumnCount(4)
        self.table.setHorizontalHeaderLabels(["Port", "Status", "Service", "Banner"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)

        layout.addWidget(title)
        layout.addWidget(self.table)

        button_layout = QHBoxLayout()
        self.export_json_btn = QPushButton("Export JSON")
        self.export_html_btn = QPushButton("Export HTML")
        self.export_pdf_btn = QPushButton("Export PDF")
        self.save_scan_btn = QPushButton("Save to Database")
        
        for btn in [self.export_json_btn, self.export_html_btn, self.export_pdf_btn, self.save_scan_btn]:
            btn.setFixedHeight(40)
            button_layout.addWidget(btn)
        
        button_layout.addStretch()
        layout.addLayout(button_layout)
        self.setLayout(layout)

        self.export_json_btn.clicked.connect(lambda: self.export_requested.emit("json"))
        self.export_html_btn.clicked.connect(lambda: self.export_requested.emit("html"))
        self.export_pdf_btn.clicked.connect(lambda: self.export_requested.emit("pdf"))
        self.save_scan_btn.clicked.connect(lambda: self.save_scan_requested.emit())

    def clear_results(self):
        self.table.setRowCount(0)

    def add_result(self, result: dict):
        row = self.table.rowCount()
        self.table.insertRow(row)

        port_item = QTableWidgetItem(str(result.get("port", "")))
        status_item = QTableWidgetItem(result.get("status", ""))
        service_item = QTableWidgetItem(result.get("service", ""))
        banner_item = QTableWidgetItem(result.get("banner", ""))

        status = result.get("status", "").lower()
        if status == "open":
            color = QColor("#16a34a")
        elif status == "closed":
            color = QColor("#dc2626")
        else:
            color = QColor("#d97706")

        for item in (port_item, status_item, service_item, banner_item):
            item.setForeground(color)

        self.table.setItem(row, 0, port_item)
        self.table.setItem(row, 1, status_item)
        self.table.setItem(row, 2, service_item)
        self.table.setItem(row, 3, banner_item)
