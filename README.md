# ReconSuite - Network Reconnaissance Platform

ReconSuite is a comprehensive, modular PyQt6 desktop application for network reconnaissance, port scanning, DNS analysis, and packet sniffing. Built with professional-grade architecture, threading, and persistence.

## Features

### Core Scanning
- **TCP Connect Scans**: Full TCP three-way handshake scanning
- **SYN Stealth Scans**: Stealth scanning using raw sockets (scapy)
- **Banner Grabbing**: Automatic service detection (HTTP, FTP, SSH)
- **Host Discovery**: ICMP ping sweep for network mapping
- **Multi-threaded Execution**: Configurable thread pool (1-128 threads)

### DNS Tools
- **A Record Lookup**: Resolve hostnames to IPv4 addresses
- **MX Records**: Mail server discovery
- **TXT Records**: Text record retrieval for verification
- **Reverse Lookup**: IP-to-hostname resolution
- **Subdomain Enumeration**: Simple subdomain discovery
- **Full DNS Info**: Comprehensive DNS information gathering

### Packet Sniffer
- **Real-time Packet Capture**: Live network traffic analysis
- **Protocol Filtering**: TCP, UDP, ICMP filtering
- **Packet Details**: Source/destination/protocol/length analysis
- **Packet Statistics**: Capture summaries

### Export System
- **JSON Export**: Machine-readable scan results with metadata
- **HTML Export**: Styled, printable HTML reports with statistics
- **PDF Export**: Professional PDF documents with scan summaries

### Data Management
- **Scan History**: SQLite-backed persistent storage
- **Scan Comparison**: Compare two scans to find new/closed ports
- **Scan Statistics**: Aggregate metrics (open ports, services, etc.)
- **Database Integrity**: Foreign key relationships and normalization

### Settings & Configuration
- **Thread Count**: 1-128 (default: 32)
- **Scan Timeout**: 0.1-30 seconds (default: 2.0)
- **Scan Profiles**: Fast, Standard, Thorough, Aggressive
- **Theme Selection**: Dark/Light modes
- **Network Interface**: Auto/eth0/wlan0/lo selection
- **Result Display**: Show/hide closed ports option
- **Persistent Storage**: JSON-based settings with application memory

### Plugin System
- **Dynamic Plugin Loading**: Load Python plugins from plugins/ directory
- **Plugin Functions**: Plugins can hook into scan workflow
- **Results Integration**: Plugin results displayed in scan console

## Architecture

### Project Structure

```
PythonProj/
├── core/                      # Core scanning and utility modules
│   ├── scanner.py            # Port scanning (TCP connect, SYN)
│   ├── banner.py             # Service detection (HTTP, FTP, SSH)
│   ├── discovery.py          # Host discovery (ping sweep)
│   ├── dns.py                # DNS resolution and lookups
│   ├── sniffer.py            # Packet capture and filtering
│   ├── settings.py           # Application settings manager
│   └── utils.py              # Utility functions and plugin loader
│
├── data/                      # Data persistence and export
│   ├── database.py           # SQLite scan history
│   ├── export.py             # JSON/HTML/PDF export
│   └── models.py             # Data models (ScanResult)
│
├── gui/                       # PyQt6 GUI components
│   ├── main_window.py        # Main application window
│   └── pages/                # Modular page components
│       ├── dashboard.py      # Overview and statistics
│       ├── scan.py           # Scan configuration UI
│       ├── results.py        # Results display and export
│       ├── dns.py            # DNS lookup interface
│       ├── sniffer.py        # Packet sniffer UI
│       ├── history.py        # Scan history management
│       └── settings.py       # Settings configuration
│
├── workers/                   # Background threading
│   ├── signal_bus.py         # Central signal hub (PyQt6 signals)
│   ├── scan_worker.py        # Threaded scan execution
│   └── sniffer_worker.py     # Threaded packet capture
│
├── plugins/                   # Extensible plugin directory
│   └── (custom plugins here)
│
├── assets/                    # Static resources
├── requirements.txt          # Python dependencies
└── README.md                 # This file
```

### Threading Architecture

ReconSuite uses PyQt6's QThreadPool with QRunnable pattern to keep the UI responsive:

1. **ScanWorker**: Executes port scans on background thread
   - Emits signals: `open_port`, `closed_port`, `progress`, `scan_finished`, `error`
   - Supports multiple scan modes: TCP Connect, SYN Stealth
   - Respects timeout and thread count settings

2. **SnifferWorker**: Captures packets on background thread
   - Emits signals: `packet_captured`, `sniffer_finished`
   - Applies protocol filters in real-time

3. **SignalBus**: Central PyQt6 signal dispatcher
   - All workers emit to signal bus
   - MainWindow connects to signal bus signals
   - Decouples UI from business logic

### Signal Flow

```
User Input (GUI Page)
    ↓
    Page Signal (e.g., scan_requested)
    ↓
    MainWindow Slot Handler
    ↓
    Create Worker + emit to ThreadPool
    ↓
    Worker executes on background thread
    ↓
    Worker emits to SignalBus
    ↓
    MainWindow slot connected to SignalBus signal
    ↓
    UI Update (thread-safe via Qt signals)
```

### Data Models

**ScanResult** (data/models.py):
```python
class ScanResult:
    port: int
    status: str  # "open", "closed"
    service: str
    banner: str
```

**Database Schema**:
```sql
scans:
  - id (PRIMARY KEY)
  - target (hostname/IP)
  - port_range (e.g., "1-1000")
  - results (JSON blob)
  - created_at (timestamp)
  - notes (text)

scan_ports:
  - id (PRIMARY KEY)
  - scan_id (FOREIGN KEY)
  - port (integer)
  - status (open/closed)
  - service (string)
  - banner (text)
```

## Installation

### Requirements

- **Python 3.9+**
- **PyQt6** (GUI framework)
- **scapy** (Optional, for SYN scanning and packet sniffing)
- **fpdf2** (Optional, for PDF export)
- **dnspython** (Optional, for advanced DNS lookups)

### Setup

1. **Clone/Extract Project**:
```bash
cd PythonProj
```

2. **Install Dependencies**:
```bash
pip install -r requirements.txt
```

3. **Optional Dependencies** (for advanced features):
```bash
pip install scapy fpdf2 dnspython
```

4. **Run Application**:
```bash
python -m gui.main_window
# or
python gui/main_window.py
```

## Usage

### Starting a Scan

1. Click **Scan** in sidebar
2. Enter target (IP address or hostname)
3. Enter port range (e.g., "1-1000", "80,443,8080")
4. Select scan mode:
   - **TCP Connect**: Standard, slower but more reliable
   - **SYN Stealth**: Fast, stealth mode (requires elevated privileges)
5. Click **Start Scan**
6. View results in **Results** page

### DNS Lookups

1. Click **DNS Tools** in sidebar
2. Enter hostname or IP
3. Select lookup type:
   - A Record
   - MX Records
   - TXT Records
   - Reverse Lookup
   - Full Info
   - Subdomain Enum
4. Results display below

### Packet Sniffer

1. Click **Sniffer** in sidebar
2. Set packet count to capture
3. Select protocols to capture (TCP/UDP/ICMP)
4. Click **Start Capture**
5. Captured packets displayed in table

### Viewing History

1. Click **History** in sidebar
2. Browse previous scans
3. Load a scan to view results
4. Compare two scans to see differences
5. Delete old scans

### Exporting Results

1. Complete a scan
2. Click **Results** page
3. Select export format:
   - **JSON**: Machine-readable
   - **HTML**: Formatted report
   - **PDF**: Professional document
4. Save to selected location

### Configuration

1. Click **Settings** in sidebar
2. Configure:
   - **Threads**: Parallel scan threads
   - **Timeout**: Connection timeout per port
   - **Scan Profile**: Predefined scan speed/aggression
   - **Theme**: Dark or Light UI
   - **Network Interface**: Which interface to use
   - **Show Closed Ports**: Include closed ports in results
3. Click **Save** to persist

## API Reference

### Core Modules

#### scanner.py
```python
def scan_port(target: str, port: int, timeout: float = 2.0) -> str
    # Returns: "open", "closed", "filtered"

def syn_scan_port(target: str, port: int, timeout: float = 2.0) -> str
    # SYN stealth scan, requires elevated privileges
```

#### dns.py
```python
class DNSTools:
    @staticmethod
    def get_a_record(hostname: str) -> str
    @staticmethod
    def get_mx_records(hostname: str) -> list[dict]
    @staticmethod
    def get_txt_records(hostname: str) -> list[str]
    @staticmethod
    def reverse_lookup(ip: str) -> str
    @staticmethod
    def enumerate_subdomains_simple(domain: str) -> list[dict]
    @staticmethod
    def get_dns_info(hostname: str) -> dict
```

#### sniffer.py
```python
class PacketSniffer:
    def __init__(self, packet_limit: int = 100)
    def set_filter(self, tcp: bool, udp: bool, icmp: bool)
    def start_capture(self, callback) -> list[dict]
    def packet_callback(self, packet)
```

#### settings.py
```python
class SettingsManager:
    def load() -> dict
    def save()
    def get(key: str, default=None)
    def set(key: str, value)
    def update(settings: dict)
```

#### database.py
```python
class DatabaseManager:
    def save_scan(target, port_range, results, notes) -> int  # Returns scan_id
    def load_scan(scan_id: int) -> dict
    def list_scans(limit: int = 50) -> list[dict]
    def compare_scans(scan_id1: int, scan_id2: int) -> dict
    def delete_scan(scan_id: int)
    def get_scan_stats() -> dict
```

#### export.py
```python
class ExportManager:
    @staticmethod
    def export_json(target, port_range, results) -> str
    @staticmethod
    def export_html(target, port_range, results) -> str
    @staticmethod
    def export_pdf(target, port_range, results) -> str
```

### GUI Pages

All GUI pages inherit from QWidget and emit signals for user interactions:

#### ScanPage
```python
# Signals:
scan_requested(target: str, port_range: str, mode: str)

# Methods:
set_progress(current: int, total: int)
append_console(message: str)
set_controls_enabled(enabled: bool)
reset()
```

#### ResultsPage
```python
# Signals:
export_requested(format: str)  # "json", "html", "pdf"
save_scan_requested()

# Methods:
add_result(result: dict)
clear_results()
```

#### DNSPage
```python
# Signals:
dns_lookup_requested(hostname: str, lookup_type: str)

# Methods:
append_output(text: str)
clear_output()
```

#### SnifferPage
```python
# Signals:
sniff_requested(packet_count: int, filters: dict)

# Methods:
add_packet(packet_info: dict)
clear_packets()
```

#### HistoryPage
```python
# Signals:
load_scan_requested(scan_id: int)
delete_scan_requested(scan_id: int)

# Methods:
populate_history(scans: list[dict])
```

#### SettingsPage
```python
# Signals:
settings_changed(settings: dict)

# Methods:
load_settings(settings: dict)
```

## Configuration Files

### settings.json
Default location: `data/settings.json`
```json
{
  "threads": 32,
  "timeout": 2.0,
  "scan_profile": "Standard",
  "theme": "Dark",
  "network_interface": "Auto",
  "show_closed_ports": false
}
```

### Database
Default location: `data/recon.db` (SQLite)

## Extending ReconSuite

### Creating Plugins

Plugins can hook into the scan workflow. Create a Python file in the `plugins/` directory:

```python
# plugins/my_plugin.py

def initialize():
    """Called when plugin loads"""
    return {
        'name': 'My Plugin',
        'version': '1.0'
    }

def on_scan_start(target: str, port_range: str) -> dict:
    """Called at scan start"""
    return {
        'plugin': 'My Plugin',
        'result': 'Scan started for ' + target
    }

def on_port_open(target: str, port: int, service: str) -> dict:
    """Called when port opens"""
    return {
        'plugin': 'My Plugin',
        'result': f'{service} service detected on {port}'
    }

def on_scan_complete(target: str, results: list) -> dict:
    """Called at scan end"""
    return {
        'plugin': 'My Plugin',
        'result': f'Found {len(results)} ports'
    }
```

### Adding New Pages

1. Create file in `gui/pages/my_page.py`:
```python
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QLabel
from PyQt6.QtCore import pyqtSignal

class MyPage(QWidget):
    my_signal = pyqtSignal(str)
    
    def __init__(self):
        super().__init__()
        layout = QVBoxLayout()
        layout.addWidget(QLabel("My Page"))
        self.setLayout(layout)
```

2. Import and add to MainWindow:
```python
from gui.pages.my_page import MyPage

# In setup_ui():
self.my_page = MyPage()
page_layout.addWidget(self.my_page)
pages.append(self.my_page)

# In setup_signals():
self.btn_my_page.clicked.connect(lambda: self.switch_page(index))
self.my_page.my_signal.connect(self.handle_my_signal)
```

## Troubleshooting

### "No libpcap provider" warning
This warning is normal. Scapy works without libpcap. For advanced packet features on Linux, install:
```bash
sudo apt-get install libpcap-dev  # Debian/Ubuntu
```

### SYN Scan not working
SYN scanning requires elevated privileges:
```bash
sudo python gui/main_window.py  # Linux/Mac
# Run as Administrator (Windows)
```

### DNS Lookups failing
Install optional DNS dependency:
```bash
pip install dnspython
```

### PDF Export failing
Install optional PDF dependency:
```bash
pip install fpdf2
```

## Performance Tips

- Use TCP Connect scans for public networks (less detection)
- Use SYN scans for authorized penetration testing (faster)
- Adjust timeout for slow networks (increase timeout, reduce threads)
- Use Fast profile for quick network surveys
- Use Thorough profile for comprehensive audits
- Export large results as JSON for processing

## Security Considerations

⚠️ **Legal Notice**: Port scanning and network reconnaissance must only be performed on systems you own or have explicit permission to scan. Unauthorized scanning is illegal in most jurisdictions.

- Always obtain written authorization before scanning
- Respect network bandwidth and server load
- Use appropriate timeouts and thread counts
- Review exported reports for sensitive information
- Store database files securely

## Requirements

See `requirements.txt` for complete dependency list:
```
PyQt6>=6.5.0
scapy>=2.5.0  # Optional, for SYN scans and packet sniffing
fpdf2>=2.7.0  # Optional, for PDF export
dnspython>=2.3.0  # Optional, for advanced DNS lookups
```

## License

This project is provided as-is for educational and authorized testing purposes.

## Version

**ReconSuite v1.0** - Full-featured network reconnaissance platform with advanced scanning, DNS tools, packet sniffing, and multi-format export.

---

**Last Updated**: 2024
**Status**: Production Ready
