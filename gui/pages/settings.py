from PyQt6.QtWidgets import (
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QSpinBox,
    QDoubleSpinBox,
    QComboBox,
    QPushButton,
    QFormLayout,
    QGroupBox,
)
from PyQt6.QtCore import pyqtSignal


class SettingsPage(QWidget):
    settings_changed = pyqtSignal(dict)

    def __init__(self):
        super().__init__()

        self.threads_spin = QSpinBox()
        self.threads_spin.setMinimum(1)
        self.threads_spin.setMaximum(128)
        self.threads_spin.setValue(32)

        self.timeout_spin = QDoubleSpinBox()
        self.timeout_spin.setMinimum(0.1)
        self.timeout_spin.setMaximum(30.0)
        self.timeout_spin.setValue(2.0)
        self.timeout_spin.setSingleStep(0.1)

        self.scan_profile = QComboBox()
        self.scan_profile.addItems(["Fast", "Standard", "Thorough", "Aggressive"])

        self.theme = QComboBox()
        self.theme.addItems(["Dark", "Light"])

        self.network_interface = QComboBox()
        self.network_interface.addItems(["Auto", "eth0", "wlan0", "lo"])

        self.show_closed = QComboBox()
        self.show_closed.addItems(["Yes", "No"])

        self.save_button = QPushButton("Save Settings")
        self.save_button.setFixedHeight(40)

        layout = QVBoxLayout()
        layout.addWidget(QLabel("Application Settings", styleSheet="font-size: 18px; font-weight: bold;"))

        form_layout = QFormLayout()
        form_layout.addRow("Thread Count:", self.threads_spin)
        form_layout.addRow("Timeout (seconds):", self.timeout_spin)
        form_layout.addRow("Scan Profile:", self.scan_profile)
        form_layout.addRow("Theme:", self.theme)
        form_layout.addRow("Network Interface:", self.network_interface)
        form_layout.addRow("Show Closed Ports:", self.show_closed)

        form_group = QGroupBox("Configuration")
        form_group.setLayout(form_layout)
        layout.addWidget(form_group)

        button_layout = QHBoxLayout()
        button_layout.addStretch()
        button_layout.addWidget(self.save_button)

        layout.addLayout(button_layout)
        layout.addStretch()

        self.setLayout(layout)
        self.save_button.clicked.connect(self.on_save_clicked)

    def on_save_clicked(self):
        settings = {
            "threads": self.threads_spin.value(),
            "timeout": self.timeout_spin.value(),
            "scan_profile": self.scan_profile.currentText(),
            "theme": self.theme.currentText().lower(),
            "network_interface": self.network_interface.currentText(),
            "show_closed_ports": self.show_closed.currentText() == "Yes",
        }
        self.settings_changed.emit(settings)

    def load_settings(self, settings: dict):
        self.threads_spin.setValue(settings.get("threads", 32))
        self.timeout_spin.setValue(settings.get("timeout", 2.0))
        
        profile = settings.get("scan_profile", "standard")
        index = self.scan_profile.findText(profile.capitalize())
        if index >= 0:
            self.scan_profile.setCurrentIndex(index)
        
        theme = settings.get("theme", "dark").capitalize()
        index = self.theme.findText(theme)
        if index >= 0:
            self.theme.setCurrentIndex(index)
        
        iface = settings.get("network_interface", "Auto")
        index = self.network_interface.findText(iface)
        if index >= 0:
            self.network_interface.setCurrentIndex(index)
        
        show_closed = "Yes" if settings.get("show_closed_ports", False) else "No"
        index = self.show_closed.findText(show_closed)
        if index >= 0:
            self.show_closed.setCurrentIndex(index)
