from PyQt6.QtCore import pyqtSignal
from PyQt6.QtWidgets import (
    QWidget,
    QLabel,
    QLineEdit,
    QPushButton,
    QTextEdit,
    QVBoxLayout,
    QHBoxLayout,
    QProgressBar,
    QComboBox,
)


class ScanPage(QWidget):
    scan_requested = pyqtSignal(str, str, str)

    def __init__(self):
        super().__init__()

        self.target_input = QLineEdit()
        self.target_input.setPlaceholderText("Enter IP or hostname")

        self.port_input = QLineEdit()
        self.port_input.setPlaceholderText("Port range (e.g. 1-1000)")

        self.scan_mode = QComboBox()
        self.scan_mode.addItems(["TCP Connect", "SYN Stealth"])

        self.scan_button = QPushButton("Start Scan")
        self.scan_button.setFixedHeight(40)

        self.progress_bar = QProgressBar()
        self.progress_bar.setValue(0)
        self.progress_bar.setTextVisible(True)

        self.status_label = QLabel("Ready to scan.")
        self.output_console = QTextEdit()
        self.output_console.setReadOnly(True)

        form_layout = QVBoxLayout()
        form_layout.addWidget(QLabel("Target"))
        form_layout.addWidget(self.target_input)
        form_layout.addWidget(QLabel("Port Range"))
        form_layout.addWidget(self.port_input)
        
        mode_layout = QHBoxLayout()
        mode_layout.addWidget(QLabel("Scan Mode:"))
        mode_layout.addWidget(self.scan_mode)
        mode_layout.addStretch()
        form_layout.addLayout(mode_layout)

        button_layout = QHBoxLayout()
        button_layout.addWidget(self.scan_button)
        form_layout.addLayout(button_layout)
        form_layout.addWidget(self.progress_bar)
        form_layout.addWidget(self.status_label)
        form_layout.addWidget(self.output_console)

        self.setLayout(form_layout)

        self.scan_button.clicked.connect(self.on_scan_button_clicked)

    def on_scan_button_clicked(self):
        target = self.target_input.text().strip()
        port_range = self.port_input.text().strip()
        mode = "syn" if self.scan_mode.currentText() == "SYN Stealth" else "tcp_connect"
        self.scan_requested.emit(target, port_range, mode)

    def append_console(self, message: str) -> None:
        self.output_console.append(message)

    def set_progress(self, current: int, total: int) -> None:
        if total <= 0:
            return
        value = int((current / total) * 100)
        self.progress_bar.setValue(value)
        self.status_label.setText(f"Progress: {current}/{total}")

    def set_controls_enabled(self, enabled: bool) -> None:
        self.scan_button.setEnabled(enabled)
        self.target_input.setEnabled(enabled)
        self.port_input.setEnabled(enabled)
        self.scan_mode.setEnabled(enabled)

    def reset(self) -> None:
        self.progress_bar.setValue(0)
        self.status_label.setText("Ready to scan.")
        self.output_console.clear()
