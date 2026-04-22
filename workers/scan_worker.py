from concurrent.futures import ThreadPoolExecutor, as_completed
from PyQt6.QtCore import QRunnable

from core.scanner import scan_port, syn_scan_port
from core.utils import normalize_port_range, resolve_target
from workers.signal_bus import SignalBus
import traceback


class ScanWorker(QRunnable):
    def __init__(
        self,
        target: str,
        port_range: str,
        signals: SignalBus,
        plugin_functions=None,
        timeout: float = 2.0,
        scan_mode: str = "tcp_connect",
        thread_count: int = 32,
    ):
        super().__init__()
        self.target = target
        self.port_range = port_range
        self.signals = signals
        self.plugin_functions = plugin_functions or []
        self.timeout = timeout
        self.scan_mode = scan_mode
        self.thread_count = thread_count
        self.setAutoDelete(True)

    def run(self):
        try:
            resolved_target = resolve_target(self.target)
            ports = normalize_port_range(self.port_range)
            total = len(ports)

            mode_name = "SYN Stealth" if self.scan_mode == "syn" else "TCP Connect"
            self.signals.log.emit(f"Scanning {self.target} ({resolved_target}) on {total} ports using {mode_name} mode.")

            scan_func = syn_scan_port if self.scan_mode == "syn" else scan_port

            with ThreadPoolExecutor(max_workers=min(self.thread_count, total)) as executor:
                futures = {
                    executor.submit(scan_func, resolved_target, port, self.timeout): port
                    for port in ports
                }

                completed = 0
                for future in as_completed(futures):
                    completed += 1
                    try:
                        result = future.result()
                    except Exception as exc:
                        result = {
                            "ip": resolved_target,
                            "port": futures[future],
                            "status": "error",
                            "service": "",
                            "banner": str(exc),
                        }

                    self.signals.progress.emit(completed, total)
                    self.signals.port_scanned.emit(result)

                    if result["status"] == "open":
                        self.signals.open_port.emit(result)
                    else:
                        self.signals.closed_port.emit(result)

                    status_upper = result["status"].upper()
                    self.signals.log.emit(
                        f"Port {result['port']}: {status_upper} - {result['service'] or 'Unknown'}"
                    )

            for plugin in self.plugin_functions:
                try:
                    plugin_result = plugin["run"](self.target)
                    self.signals.plugin_result.emit({
                        "plugin": plugin["name"],
                        "target": self.target,
                        "result": plugin_result,
                    })
                except Exception as exc:
                    self.signals.log.emit(f"Plugin {plugin['name']} failed: {exc}")

            self.signals.scan_finished.emit(self.target)
        except Exception as exc:
            self.signals.error.emit(str(exc))
            self.signals.log.emit(traceback.format_exc())
