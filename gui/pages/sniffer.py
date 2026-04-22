from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QCheckBox,
    QSpinBox,
)
from PyQt6.QtCore import pyqtSignal, Qt


class SnifferPage(QWidget):
    sniff_requested = pyqtSignal(int, dict)

    def __init__(self):
        super().__init__()

        self.packet_count_spin = QSpinBox()
        self.packet_count_spin.setMinimum(1)
        self.packet_count_spin.setMaximum(10000)
        self.packet_count_spin.setValue(100)

        self.filter_tcp = QCheckBox("TCP")
        self.filter_tcp.setChecked(True)

        self.filter_udp = QCheckBox("UDP")
        self.filter_udp.setChecked(True)

        self.filter_icmp = QCheckBox("ICMP")
        self.filter_icmp.setChecked(True)

        self.start_button = QPushButton("Start Capture")
        self.start_button.setFixedHeight(40)

        self.stop_button = QPushButton("Stop Capture")
        self.stop_button.setFixedHeight(40)
        self.stop_button.setEnabled(False)

        self.packets_table = QTableWidget()
        self.packets_table.setColumnCount(4)
        self.packets_table.setHorizontalHeaderLabels(["Source", "Destination", "Protocol", "Length"])

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Packet Sniffer", styleSheet="font-size: 18px; font-weight: bold;"))

        control_layout = QHBoxLayout()
        control_layout.addWidget(QLabel("Packets:"))
        control_layout.addWidget(self.packet_count_spin)
        control_layout.addWidget(QLabel("Filter:"))
        control_layout.addWidget(self.filter_tcp)
        control_layout.addWidget(self.filter_udp)
        control_layout.addWidget(self.filter_icmp)
        control_layout.addStretch()
        control_layout.addWidget(self.start_button)
        control_layout.addWidget(self.stop_button)

        layout.addLayout(control_layout)
        layout.addWidget(self.packets_table)

        self.setLayout(layout)
        self.start_button.clicked.connect(self.on_start_clicked)

    def on_start_clicked(self):
        filters = {
            "tcp": self.filter_tcp.isChecked(),
            "udp": self.filter_udp.isChecked(),
            "icmp": self.filter_icmp.isChecked(),
        }
        self.sniff_requested.emit(self.packet_count_spin.value(), filters)

    def add_packet(self, packet_info: dict):
        row = self.packets_table.rowCount()
        self.packets_table.insertRow(row)

        self.packets_table.setItem(row, 0, QTableWidgetItem(packet_info.get("source", "")))
        self.packets_table.setItem(row, 1, QTableWidgetItem(packet_info.get("destination", "")))
        self.packets_table.setItem(row, 2, QTableWidgetItem(packet_info.get("protocol", "")))
        self.packets_table.setItem(row, 3, QTableWidgetItem(str(packet_info.get("length", ""))))

    def clear_packets(self):
        self.packets_table.setRowCount(0)
