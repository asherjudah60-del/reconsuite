from typing import Dict
import socket
import time

from .banner import grab_banner
from .utils import resolve_target

try:
    from scapy.all import IP, TCP, sr1
    SCAPY_AVAILABLE = True
except ImportError:
    SCAPY_AVAILABLE = False


def scan_port(host: str, port: int, timeout: float = 2.0) -> Dict[str, str]:
    item = {
        "ip": host,
        "port": port,
        "status": "closed",
        "service": "",
        "banner": "",
    }

    try:
        ip = resolve_target(host)
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
            sock.settimeout(timeout)
            code = sock.connect_ex((ip, port))
            if code == 0:
                item["status"] = "open"
                banner = grab_banner(ip, port, timeout)
                item["service"] = banner.get("service", "Unknown")
                item["banner"] = banner.get("banner", "")
            else:
                item["status"] = "closed"
    except Exception:
        item["status"] = "closed"

    return item


def syn_scan_port(host: str, port: int, timeout: float = 2.0) -> Dict[str, str]:
    item = {
        "ip": host,
        "port": port,
        "status": "closed",
        "service": "",
        "banner": "",
    }

    if not SCAPY_AVAILABLE:
        return scan_port(host, port, timeout)

    try:
        ip = resolve_target(host)
        
        packet = IP(dst=ip) / TCP(dport=port, flags="S")
        response = sr1(packet, timeout=timeout, verbose=False)
        
        if response is None:
            item["status"] = "filtered"
        elif response.haslayer(TCP):
            tcp_layer = response[TCP]
            if tcp_layer.flags == "SA":
                item["status"] = "open"
                banner = grab_banner(ip, port, timeout)
                item["service"] = banner.get("service", "Unknown")
                item["banner"] = banner.get("banner", "")
            elif tcp_layer.flags == "RA":
                item["status"] = "closed"
        else:
            item["status"] = "filtered"
    except Exception:
        item["status"] = "error"

    return item
