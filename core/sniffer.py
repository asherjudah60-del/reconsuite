from typing import Optional

try:
    from scapy.all import sniff, IP, TCP, UDP, ICMP
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False


class PacketSniffer:
    def __init__(self, interface: Optional[str] = None, packet_count: int = 100):
        self.interface = interface
        self.packet_count = packet_count
        self.packets = []
        self.filters = {"tcp": True, "udp": True, "icmp": True}

    def set_filter(self, protocol: str, enabled: bool):
        self.filters[protocol.lower()] = enabled

    def packet_callback(self, packet):
        if not SCAPY_AVAILABLE:
            return
        
        packet_info = {
            "source": "Unknown",
            "destination": "Unknown",
            "protocol": "Unknown",
            "length": len(packet),
            "info": "",
        }
        
        try:
            if IP in packet:
                packet_info["source"] = packet[IP].src
                packet_info["destination"] = packet[IP].dst
                
                if TCP in packet:
                    packet_info["protocol"] = "TCP"
                    packet_info["info"] = f"Port {packet[TCP].dport}"
                elif UDP in packet:
                    packet_info["protocol"] = "UDP"
                    packet_info["info"] = f"Port {packet[UDP].dport}"
                elif ICMP in packet:
                    packet_info["protocol"] = "ICMP"
                    packet_info["info"] = f"Type {packet[ICMP].type}"
        except Exception:
            pass
        
        protocol = packet_info["protocol"].lower()
        if protocol in self.filters and self.filters[protocol]:
            self.packets.append(packet_info)

    def start_capture(self) -> list:
        if not SCAPY_AVAILABLE:
            return []
        
        self.packets = []
        try:
            sniff(
                iface=self.interface,
                prn=self.packet_callback,
                count=self.packet_count,
                store=False,
                verbose=False,
            )
        except Exception:
            pass
        
        return self.packets
