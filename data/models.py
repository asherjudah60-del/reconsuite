from dataclasses import dataclass


@dataclass
class ScanResult:
    ip: str
    port: int
    status: str
    service: str
    banner: str


@dataclass
class PluginResult:
    plugin_name: str
    target: str
    result: dict
