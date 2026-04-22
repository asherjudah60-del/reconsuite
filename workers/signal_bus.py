from PyQt6.QtCore import QObject, pyqtSignal


class SignalBus(QObject):
    open_port = pyqtSignal(dict)
    closed_port = pyqtSignal(dict)
    port_scanned = pyqtSignal(dict)
    progress = pyqtSignal(int, int)
    scan_finished = pyqtSignal(str)
    log = pyqtSignal(str)
    error = pyqtSignal(str)
    plugin_result = pyqtSignal(dict)
    
    packet_captured = pyqtSignal(dict)
    sniffer_finished = pyqtSignal(list)
    dns_result = pyqtSignal(dict)
