from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QProgressBar,
    QComboBox,
)
from PyQt6.QtCore import pyqtSignal


class DNSPage(QWidget):
    dns_lookup_requested = pyqtSignal(str, str)

    def __init__(self):
        super().__init__()

        self.hostname_input = QLineEdit()
        self.hostname_input.setPlaceholderText("Enter hostname or IP address")

        self.lookup_type = QComboBox()
        self.lookup_type.addItems(["A Record", "MX Records", "TXT Records", "Reverse Lookup", "Full Info", "Subdomain Enum"])

        self.lookup_button = QPushButton("Perform Lookup")
        self.lookup_button.setFixedHeight(40)

        self.output_text = QTextEdit()
        self.output_text.setReadOnly(True)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("DNS Lookup Tool", styleSheet="font-size: 18px; font-weight: bold;"))
        
        input_layout = QHBoxLayout()
        input_layout.addWidget(self.hostname_input)
        input_layout.addWidget(self.lookup_type)
        input_layout.addWidget(self.lookup_button)
        
        layout.addLayout(input_layout)
        layout.addWidget(self.output_text)

        self.setLayout(layout)
        self.lookup_button.clicked.connect(self.on_lookup_clicked)

    def on_lookup_clicked(self):
        hostname = self.hostname_input.text().strip()
        lookup_type = self.lookup_type.currentText()
        if hostname:
            self.dns_lookup_requested.emit(hostname, lookup_type)

    def append_output(self, message: str):
        self.output_text.append(message)

    def clear_output(self):
        self.output_text.clear()
