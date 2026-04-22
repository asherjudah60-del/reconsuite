import json
from datetime import datetime
from pathlib import Path
from typing import List

from data.models import ScanResult


class ExportManager:
    @staticmethod
    def export_json(
        target: str,
        port_range: str,
        results: List[ScanResult],
        output_path: str | None = None
    ) -> str:
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"scan_{target}_{timestamp}.json"
        
        data = {
            "metadata": {
                "target": target,
                "port_range": port_range,
                "timestamp": datetime.now().isoformat(),
                "total_ports_scanned": len(results),
                "open_ports": len([r for r in results if r.status == "open"]),
            },
            "results": [
                {
                    "ip": r.ip,
                    "port": r.port,
                    "status": r.status,
                    "service": r.service,
                    "banner": r.banner,
                }
                for r in results
            ],
        }
        
        with open(output_path, "w") as f:
            json.dump(data, f, indent=2)
        
        return output_path

    @staticmethod
    def export_html(
        target: str,
        port_range: str,
        results: List[ScanResult],
        output_path: str | None = None
    ) -> str:
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"scan_{target}_{timestamp}.html"
        
        open_ports = [r for r in results if r.status == "open"]
        
        html_content = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <title>ReconSuite Scan Report - {target}</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; background-color: #f5f5f5; }}
                .container {{ max-width: 1000px; margin: 0 auto; background-color: white; padding: 20px; border-radius: 8px; }}
                h1, h2 {{ color: #333; }}
                .metadata {{ background-color: #f9f9f9; padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
                table {{ width: 100%; border-collapse: collapse; margin-bottom: 20px; }}
                th {{ background-color: #2563eb; color: white; padding: 10px; text-align: left; }}
                td {{ padding: 10px; border-bottom: 1px solid #ddd; }}
                tr:hover {{ background-color: #f5f5f5; }}
                .open {{ color: #16a34a; font-weight: bold; }}
                .closed {{ color: #dc2626; }}
                .stats {{ display: grid; grid-template-columns: 1fr 1fr; gap: 20px; margin-bottom: 20px; }}
                .stat-box {{ background-color: #f0f0f0; padding: 15px; border-radius: 5px; }}
            </style>
        </head>
        <body>
            <div class="container">
                <h1>ReconSuite Scan Report</h1>
                
                <div class="metadata">
                    <p><strong>Target:</strong> {target}</p>
                    <p><strong>Port Range:</strong> {port_range}</p>
                    <p><strong>Scan Time:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
                </div>
                
                <div class="stats">
                    <div class="stat-box">
                        <h3>Total Ports Scanned</h3>
                        <p style="font-size: 24px; margin: 0;">{len(results)}</p>
                    </div>
                    <div class="stat-box">
                        <h3>Open Ports</h3>
                        <p style="font-size: 24px; margin: 0; color: #16a34a;">{len(open_ports)}</p>
                    </div>
                </div>
                
                <h2>Open Ports</h2>
                <table>
                    <tr>
                        <th>Port</th>
                        <th>Status</th>
                        <th>Service</th>
                        <th>Banner</th>
                    </tr>
        """
        
        for result in sorted(open_ports, key=lambda r: r.port):
            html_content += f"""
                    <tr>
                        <td>{result.port}</td>
                        <td class="open">{result.status.upper()}</td>
                        <td>{result.service or 'Unknown'}</td>
                        <td>{result.banner or '-'}</td>
                    </tr>
            """
        
        html_content += """
                </table>
                
                <h2>All Results</h2>
                <table>
                    <tr>
                        <th>Port</th>
                        <th>Status</th>
                        <th>Service</th>
                        <th>Banner</th>
                    </tr>
        """
        
        for result in sorted(results, key=lambda r: r.port):
            status_class = "open" if result.status == "open" else "closed"
            html_content += f"""
                    <tr>
                        <td>{result.port}</td>
                        <td class="{status_class}">{result.status.upper()}</td>
                        <td>{result.service or 'Unknown'}</td>
                        <td>{result.banner or '-'}</td>
                    </tr>
            """
        
        html_content += """
                </table>
            </div>
        </body>
        </html>
        """
        
        with open(output_path, "w") as f:
            f.write(html_content)
        
        return output_path

    @staticmethod
    def export_pdf(
        target: str,
        port_range: str,
        results: List[ScanResult],
        output_path: str | None = None
    ) -> str:
        try:
            from fpdf import FPDF
        except ImportError:
            raise ImportError("fpdf2 is required for PDF export. Install with: pip install fpdf2")
        
        if not output_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_path = f"scan_{target}_{timestamp}.pdf"
        
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", "B", 16)
        pdf.cell(0, 10, "ReconSuite Scan Report", ln=True)
        
        pdf.set_font("Arial", "", 10)
        pdf.ln(5)
        pdf.cell(0, 5, f"Target: {target}", ln=True)
        pdf.cell(0, 5, f"Port Range: {port_range}", ln=True)
        pdf.cell(0, 5, f"Scan Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True)
        
        open_ports = [r for r in results if r.status == "open"]
        pdf.ln(5)
        pdf.set_font("Arial", "B", 12)
        pdf.cell(0, 5, f"Summary: {len(open_ports)} open ports out of {len(results)} scanned", ln=True)
        
        pdf.set_font("Arial", "B", 11)
        pdf.ln(3)
        pdf.cell(0, 5, "Open Ports:", ln=True)
        
        pdf.set_font("Arial", "", 9)
        for result in sorted(open_ports, key=lambda r: r.port):
            service = result.service or "Unknown"
            banner_short = (result.banner[:30] + "...") if result.banner and len(result.banner) > 30 else (result.banner or "-")
            pdf.cell(0, 4, f"  Port {result.port}: {service} - {banner_short}", ln=True)
        
        pdf.output(output_path)
        return output_path
