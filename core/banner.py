import socket
from typing import Dict


def _read_socket(socket_obj: socket.socket, size: int = 4096) -> str:
    try:
        return socket_obj.recv(size).decode("utf-8", errors="ignore").strip()
    except Exception:
        return ""


def _guess_http_banner(data: str) -> str:
    if not data:
        return ""

    for line in data.splitlines():
        if line.lower().startswith("server:"):
            return line.split(":", 1)[1].strip()
    return data.splitlines()[0] if data.splitlines() else ""


def grab_banner(host: str, port: int, timeout: float = 2.0) -> Dict[str, str]:
    result = {"service": "Unknown", "banner": ""}

    try:
        with socket.create_connection((host, port), timeout=timeout) as sock:
            sock.settimeout(timeout)
            if port in (80, 443):
                request = f"HEAD / HTTP/1.1\r\nHost: {host}\r\nConnection: close\r\n\r\n"
                sock.sendall(request.encode("utf-8", errors="ignore"))
                response = _read_socket(sock)
                result["service"] = "HTTP"
                result["banner"] = _guess_http_banner(response)
            elif port == 21:
                banner = _read_socket(sock)
                result["service"] = "FTP"
                result["banner"] = banner
            elif port == 22:
                banner = _read_socket(sock)
                result["service"] = "SSH"
                result["banner"] = banner
            else:
                try:
                    sock.sendall(b"\r\n")
                except Exception:
                    pass
                banner = _read_socket(sock)
                result["banner"] = banner
    except Exception:
        pass

    return result
