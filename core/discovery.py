import ipaddress
import platform
import socket
import subprocess
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List, Dict


def ping_host(address: str, timeout: float = 1.0) -> bool:
    try:
        if platform.system().lower() == "windows":
            command = ["ping", "-n", "1", "-w", str(int(timeout * 1000)), address]
        else:
            command = ["ping", "-c", "1", "-W", str(int(timeout)), address]

        completed = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=timeout + 1,
        )
        return completed.returncode == 0
    except Exception:
        return False


def tcp_ping(address: str, timeout: float = 1.0) -> bool:
    try:
        with socket.create_connection((address, 80), timeout=timeout):
            return True
    except Exception:
        return False


def discover_hosts(network: str, timeout: float = 1.0) -> List[Dict[str, str]]:
    network = ipaddress.ip_network(network, strict=False)
    results = []

    def ping_address(addr):
        target = str(addr)
        alive = ping_host(target, timeout)
        if not alive:
            alive = tcp_ping(target, timeout)
        return {"ip": target, "alive": alive}

    with ThreadPoolExecutor(max_workers=50) as executor:
        futures = {executor.submit(ping_address, addr): addr for addr in network.hosts()}
        for future in as_completed(futures):
            result = future.result()
            if result["alive"]:
                results.append(result)

    return sorted(results, key=lambda item: item["ip"])
