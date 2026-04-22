# ReconSuite - Getting Started Guide

## Quick Start (5 minutes)

### 1. Install Requirements

```bash
pip install PyQt6 scapy fpdf2 dnspython matplotlib
```

### 2. Run the Application

```bash
cd PythonProj
python gui/main_window.py
```

### 3. Your First Scan

1. Click **Scan** in the left sidebar
2. Enter target: `scanme.nmap.org` (public test target)
3. Enter port range: `20-25,80,443`
4. Select mode: **TCP Connect**
5. Click **Start Scan**
6. View results in **Results** tab
7. Click **Save** to store in history
8. Click **Export JSON** to download results

## Complete User Guide

### Dashboard

The **Dashboard** page provides an overview:
- **Scan Count**: Total scans performed in this session
- **Total Open Ports**: Sum of all open ports found
- **Latest Target**: Most recently scanned hostname
- Quick statistics about your scanning activity

### Scanning

#### Starting a Scan

**Scan Page** allows you to:

1. **Target**: Enter hostname or IP address
   - Single: `192.168.1.1`
   - Hostname: `google.com`

2. **Port Range**: Specify ports to scan
   - Range: `1-1000`
   - Multiple: `80,443,8080`
   - Combined: `1-100,443,8080-8090`

3. **Scan Mode**:
   - **TCP Connect**: Standard three-way handshake
     - Requires: No special privileges
     - Speed: Slower but reliable
     - Best for: Public targets, firewalls
   - **SYN Stealth**: Raw socket SYN scan
     - Requires: Administrator/root
     - Speed: Faster, less logging
     - Best for: Authorized penetration testing

4. **Progress Indicator**: Shows real-time scan progress

5. **Console Output**: Live scan activity log

### Results

The **Results** page displays:

#### Results Table
Columns:
- **Port**: Port number
- **Status**: "open" (green) or "closed" (gray)
- **Service**: Detected service (HTTP, SSH, etc.)
- **Banner**: Service information if available

#### Export Formats

**JSON Export**:
- Machine-readable format
- Includes metadata (timestamp, target, port range)
- Best for: Automation, programmatic analysis
- File: `scan_[target]_[timestamp].json`

**HTML Export**:
- Styled HTML report
- Includes statistics and formatting
- Best for: Sharing, documentation
- File: `scan_[target]_[timestamp].html`

**PDF Export**:
- Professional PDF document
- Includes scan summary and port table
- Best for: Client reports
- File: `scan_[target]_[timestamp].pdf`

#### Actions
- **Save Scan**: Store in history database
- **Export JSON/HTML/PDF**: Generate reports
- **Clear**: Clear current results

### DNS Tools

The **DNS Tools** page provides:

#### Lookup Types

1. **A Record**
   - Resolves hostname to IPv4 address
   - Example: `google.com` → `142.251.41.14`

2. **MX Records**
   - Mail server records
   - Shows priority and hostname
   - Example: `gmail.com` → `5 gmail-smtp-in.l.google.com`

3. **TXT Records**
   - Text records for verification
   - Often used for SPF, DKIM, DMARC
   - Example: `v=spf1 include:_spf.google.com ~all`

4. **Reverse Lookup**
   - Resolves IP address to hostname
   - Example: `8.8.8.8` → `dns.google`

5. **Full Info**
   - Comprehensive DNS information
   - All record types in one query

6. **Subdomain Enum**
   - Attempts common subdomain discovery
   - Example: `www`, `mail`, `ftp`, `api`, etc.

### Packet Sniffer

The **Sniffer** page allows real-time packet capture:

#### Configuration

1. **Packet Count**: Number of packets to capture (default: 100)

2. **Protocols**: Select which protocols to capture
   - **TCP**: Transmission Control Protocol
   - **UDP**: User Datagram Protocol
   - **ICMP**: Internet Control Message Protocol

3. **Start/Stop**: Begin packet capture

#### Captured Packets

Table columns:
- **Source**: Source IP:port
- **Destination**: Destination IP:port
- **Protocol**: TCP/UDP/ICMP
- **Length**: Packet size in bytes

### History

The **History** page manages previous scans:

#### Scan List

Table shows all saved scans:
- **ID**: Scan identifier
- **Target**: Hostname or IP scanned
- **Port Range**: Ports that were scanned
- **Date**: When scan was performed

#### Actions

1. **Load Scan**: Load previous scan results
   - Displays results in Results page
   - Can re-export or re-save

2. **Compare Scans**: Find differences between two scans
   - Shows newly opened ports
   - Shows newly closed ports
   - Shows unchanged ports

3. **Delete Scan**: Remove from history
   - Confirmation required
   - Irreversible

### Settings

The **Settings** page configures application behavior:

#### Scan Configuration

1. **Thread Count** (1-128, default: 32)
   - Number of parallel scan threads
   - Higher = faster but more network load
   - Lower = slower but less intensive

2. **Timeout** (0.1-30 seconds, default: 2.0)
   - Time to wait for connection response
   - Higher = more reliable for slow networks
   - Lower = faster but may miss ports

#### Scan Profiles

Preset configurations:
- **Fast**: 8 threads, 1.0s timeout (quick surveys)
- **Standard**: 32 threads, 2.0s timeout (balanced)
- **Thorough**: 64 threads, 5.0s timeout (comprehensive)
- **Aggressive**: 128 threads, 0.5s timeout (maximum speed)

#### Display Configuration

1. **Theme**: Dark or Light UI (default: Dark)

2. **Network Interface**: Which interface to use
   - **Auto**: Automatic detection
   - Specific interface: eth0, wlan0, lo, etc.

3. **Show Closed Ports**: Include closed ports in results
   - Yes: Show all port states
   - No: Only show open ports

#### Persistence

All settings are automatically saved to `data/settings.json` and restored on application start.

## Common Tasks

### Task 1: Quick Network Survey

```
1. Click Scan
2. Enter: 192.168.1.0/24 (or 192.168.1.1)
3. Port Range: 22,80,443,3306,5432
4. Mode: TCP Connect
5. Start Scan
6. Review open ports
```

### Task 2: Deep Port Scan

```
1. Click Scan
2. Enter: target.com
3. Port Range: 1-65535 (all ports)
4. Click Settings
5. Select "Thorough" profile
6. Click Scan > Start Scan
7. Wait for completion
```

### Task 3: Service Enumeration

```
1. Click DNS Tools
2. Enter: target.com
3. Select "Full Info"
4. Review A, MX, TXT records
5. Export results if needed
```

### Task 4: Generate Report

```
1. Complete a scan
2. Click Results
3. Review findings
4. Click Export PDF
5. Save to desired location
6. Open PDF in viewer
```

### Task 5: Compare Two Scans

```
1. Click History
2. Find two scans of same target
3. Note their IDs
4. Click Compare
5. Select two scans
6. Review differences
```

## Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `1` | Go to Dashboard |
| `2` | Go to Scan |
| `3` | Go to Results |
| `4` | Go to DNS Tools |
| `5` | Go to Sniffer |
| `6` | Go to History |
| `7` | Go to Settings |

## Tips & Tricks

### Performance

1. **Reduce scan time**: Use Fast profile + fewer threads
2. **Improve reliability**: Use Thorough profile + higher timeout
3. **Scan multiple targets**: Use common port lists (22, 80, 443, 3306, 5432)
4. **Avoid detection**: Use SYN mode with longer timeouts

### Network

1. **VPN**: Route through VPN for anonymity (if authorized)
2. **Proxies**: Socks5 proxies for routing (modify core/scanner.py)
3. **Bandwidth**: Reduce threads if experiencing lag
4. **Firewall**: Some IDS may block high-rate scanning

### Data Management

1. **Archive**: Regularly export and backup results
2. **Organization**: Keep target lists in external files
3. **Comparison**: Compare scans to detect changes
4. **Automation**: Use JSON exports for integration

## Troubleshooting

### Application won't start

**Issue**: "No module named 'PyQt6'"
```bash
pip install PyQt6
```

**Issue**: "Command not found: python"
```bash
# Use python3 instead
python3 gui/main_window.py
```

### Scans not starting

**Issue**: "Target required"
- Ensure target field is not empty
- Try: `127.0.0.1` or `localhost`

**Issue**: "Invalid port range"
- Format: `80` or `80-100` or `80,443,8080`
- No spaces between ports

### No results appearing

**Issue**: "All ports showing closed"
- Increase timeout in Settings
- Try TCP Connect mode (more reliable)
- Verify target is reachable: `ping target`

**Issue**: "Scan hangs"
- Click Stop (if available)
- Increase timeout threshold
- Reduce thread count
- Check network connectivity

### DNS lookups failing

**Issue**: "Could not resolve hostname"
- Install dependency: `pip install dnspython`
- Verify hostname: `nslookup google.com`
- Check internet connection

### Packet sniffer not capturing

**Issue**: "No packets captured"
- Ensure network interface is selected
- On Windows: Run as Administrator
- On Mac: Grant permissions to Python
- On Linux: Use `sudo`

### Export not working

**Issue**: "Permission denied" or "Cannot write file"
- Check write permissions to data/ directory
- Ensure disk has free space
- For PDF: Install fpdf2: `pip install fpdf2`

## Advanced Usage

### Using from Command Line

```bash
# Import and use directly
python -c "
from core.scanner import scan_port
result = scan_port('127.0.0.1', 80, timeout=2.0)
print(f'Port 80: {result}')
"
```

### Batch Scanning

Create `batch_scan.py`:
```python
from core.scanner import scan_port
import sys

targets = ['192.168.1.1', '192.168.1.2', '192.168.1.3']
ports = [22, 80, 443]

for target in targets:
    print(f"\n=== Scanning {target} ===")
    for port in ports:
        result = scan_port(target, port, timeout=2.0)
        print(f"Port {port}: {result}")
```

Run:
```bash
python batch_scan.py
```

### Custom Plugins

See [README.md](README.md#creating-plugins) for plugin development guide.

## Getting Help

### Documentation
- See [README.md](README.md) for comprehensive documentation
- Check `gui/pages/` for page implementations
- Review `core/` for scanning logic

### Issue Troubleshooting
1. Check error message carefully
2. Review above Troubleshooting section
3. Check internet connectivity
4. Verify target is accessible
5. Check file permissions

## Next Steps

1. **Try a scan**: Start with `scanme.nmap.org`
2. **Export results**: Generate a PDF report
3. **Explore features**: Try DNS tools and sniffer
4. **Read documentation**: See [README.md](README.md)
5. **Create plugins**: Extend functionality

---

**Happy Scanning!**

*Remember: Only scan systems you own or have explicit permission to scan.*
