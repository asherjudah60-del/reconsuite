import json
from pathlib import Path
from typing import Any, Dict


class SettingsManager:
    def __init__(self, path: str | None = None):
        self.settings_path = Path(path or Path(__file__).resolve().parents[1] / "settings.json")
        self.defaults = {
            "threads": 32,
            "timeout": 2.0,
            "scan_profile": "standard",
            "theme": "dark",
            "network_interface": "auto",
            "show_closed_ports": False,
            "dns_timeout": 5.0,
            "packet_count": 100,
        }
        self.settings = self.load()

    def load(self) -> Dict[str, Any]:
        if self.settings_path.exists():
            try:
                with open(self.settings_path, "r") as f:
                    loaded = json.load(f)
                    return {**self.defaults, **loaded}
            except Exception:
                return self.defaults.copy()
        return self.defaults.copy()

    def save(self) -> None:
        try:
            with open(self.settings_path, "w") as f:
                json.dump(self.settings, f, indent=2)
        except Exception:
            pass

    def get(self, key: str, default: Any = None) -> Any:
        return self.settings.get(key, default)

    def set(self, key: str, value: Any) -> None:
        self.settings[key] = value
        self.save()

    def update(self, data: Dict[str, Any]) -> None:
        self.settings.update(data)
        self.save()
