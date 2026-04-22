import importlib.util
import ipaddress
import socket
from pathlib import Path
from typing import Any, Callable, Dict, List


def normalize_port_range(port_range: str) -> List[int]:
    if not port_range:
        raise ValueError("Port range is required.")

    normalized = []
    for part in port_range.split(","):
        part = part.strip()
        if not part:
            continue

        if "-" in part:
            start_text, end_text = part.split("-", 1)
            start = int(start_text.strip())
            end = int(end_text.strip())
            if start < 1 or end < 1 or start > end or end > 65535:
                raise ValueError("Invalid port range: %s" % part)
            normalized.extend(range(start, end + 1))
        else:
            port = int(part)
            if port < 1 or port > 65535:
                raise ValueError("Invalid port: %s" % part)
            normalized.append(port)

    if not normalized:
        raise ValueError("No valid ports found in range.")

    return sorted(set(normalized))


def resolve_target(target: str) -> str:
    target = target.strip()
    if not target:
        raise ValueError("Target address is required.")

    try:
        ipaddress.ip_address(target)
        return target
    except ValueError:
        pass

    try:
        resolved = socket.gethostbyname(target)
        return resolved
    except socket.gaierror as exc:
        raise ValueError(f"Unable to resolve target '{target}': {exc}")


def load_plugins(directory: str | None = None) -> List[Dict[str, Any]]:
    root = Path(__file__).resolve().parents[1]
    plugin_dir = Path(directory or root / "plugins")
    plugins: List[Dict[str, Any]] = []

    if not plugin_dir.exists():
        return plugins

    for plugin_file in plugin_dir.glob("*.py"):
        if plugin_file.name == "__init__.py":
            continue

        spec = importlib.util.spec_from_file_location(plugin_file.stem, plugin_file)
        if not spec or not spec.loader:
            continue

        module = importlib.util.module_from_spec(spec)
        try:
            spec.loader.exec_module(module)
        except Exception:
            continue

        if getattr(module, "name", None) and callable(getattr(module, "run", None)):
            plugins.append({"name": module.name, "run": module.run})

    return plugins
