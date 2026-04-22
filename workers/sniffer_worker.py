from PyQt6.QtCore import QRunnable

from core.sniffer import PacketSniffer
from workers.signal_bus import SignalBus


class SnifferWorker(QRunnable):
    def __init__(
        self,
        signals: SignalBus,
        interface: str | None = None,
        packet_count: int = 100,
        filters: dict | None = None,
    ):
        super().__init__()
        self.signals = signals
        self.interface = interface
        self.packet_count = packet_count
        self.filters = filters or {}
        self.setAutoDelete(True)

    def run(self):
        try:
            sniffer = PacketSniffer(self.interface, self.packet_count)
            
            for protocol, enabled in self.filters.items():
                sniffer.set_filter(protocol, enabled)
            
            self.signals.log.emit(f"Starting packet capture on {self.packet_count} packets...")
            packets = sniffer.start_capture()
            
            for packet in packets:
                self.signals.packet_captured.emit(packet)
            
            self.signals.log.emit(f"Captured {len(packets)} packets.")
            self.signals.sniffer_finished.emit(packets)
        except Exception as exc:
            self.signals.error.emit(f"Sniffer error: {str(exc)}")
