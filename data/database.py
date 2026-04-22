import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Dict, List, Optional, Union

from data.models import ScanResult


class DatabaseManager:
    def __init__(self, path: Optional[str] = None):
        self.db_path = Path(path) if path else Path(__file__).resolve().parents[1] / "reconsuite.db"
        self.connection = sqlite3.connect(str(self.db_path), check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON;")
        self._create_tables()

    def _create_tables(self) -> None:
        cursor = self.connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS scans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                target TEXT NOT NULL,
                scan_type TEXT NOT NULL,
                port_range TEXT,
                notes TEXT,
                created_at TIMESTAMP NOT NULL
            )
            """
        )

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                scan_id INTEGER NOT NULL,
                ip TEXT,
                port INTEGER NOT NULL,
                status TEXT NOT NULL,
                service TEXT,
                banner TEXT,
                FOREIGN KEY(scan_id) REFERENCES scans(id) ON DELETE CASCADE
            )
            """
        )

        self.connection.commit()

    def _normalize_results(self, results: List[Union[ScanResult, Dict]]) -> List[Dict]:
        normalized: List[Dict] = []
        for result in results:
            if isinstance(result, ScanResult):
                normalized.append(result.__dict__)
            elif isinstance(result, dict):
                normalized.append(result)
            else:
                raise TypeError("Results must be ScanResult instances or dictionaries.")
        return normalized

    def _save_results(self, scan_id: int, results: List[Union[ScanResult, Dict]]) -> None:
        cursor = self.connection.cursor()
        normalized = self._normalize_results(results)

        cursor.executemany(
            "INSERT INTO results (scan_id, ip, port, status, service, banner) VALUES (?, ?, ?, ?, ?, ?)",
            [
                (
                    scan_id,
                    result.get("ip"),
                    result.get("port"),
                    result.get("status"),
                    result.get("service"),
                    result.get("banner"),
                )
                for result in normalized
            ],
        )
        self.connection.commit()

    def save_scan(
        self,
        target: str,
        scan_type: str,
        results: List[Union[ScanResult, Dict]],
        port_range: str = "",
        notes: str = "",
        created_at: Optional[str] = None,
    ) -> int:
        timestamp = created_at or datetime.utcnow().isoformat(sep=" ", timespec="seconds")
        cursor = self.connection.cursor()

        cursor.execute(
            "INSERT INTO scans (target, scan_type, port_range, notes, created_at) VALUES (?, ?, ?, ?, ?)",
            (target, scan_type, port_range, notes, timestamp),
        )
        scan_id = cursor.lastrowid
        self.connection.commit()

        self._save_results(scan_id, results)
        return scan_id

    def _row_to_scan(self, row: sqlite3.Row) -> Dict:
        return {
            "id": row["id"],
            "target": row["target"],
            "scan_type": row["scan_type"],
            "port_range": row["port_range"],
            "notes": row["notes"],
            "created_at": row["created_at"],
        }

    def _row_to_result(self, row: sqlite3.Row) -> Dict:
        return {
            "id": row["id"],
            "scan_id": row["scan_id"],
            "ip": row["ip"],
            "port": row["port"],
            "status": row["status"],
            "service": row["service"],
            "banner": row["banner"],
        }

    def list_scans(self, limit: int = 50, order: str = "DESC") -> List[Dict]:
        order = "DESC" if order.upper() != "ASC" else "ASC"
        cursor = self.connection.cursor()
        cursor.execute(
            f"SELECT id, target, scan_type, port_range, notes, created_at FROM scans ORDER BY created_at {order} LIMIT ?",
            (limit,),
        )
        rows = cursor.fetchall()

        return [self._row_to_scan(row) for row in rows]

    def load_scan(self, scan_id: int) -> Optional[Dict]:
        scan = self._load_scan_metadata(scan_id)
        if not scan:
            return None

        scan["results"] = self.load_scan_results(scan_id)
        scan["open_ports"] = self.get_open_ports(scan_id)
        return scan

    def _load_scan_metadata(self, scan_id: int) -> Optional[Dict]:
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT id, target, scan_type, port_range, notes, created_at FROM scans WHERE id = ?",
            (scan_id,),
        )
        row = cursor.fetchone()
        return self._row_to_scan(row) if row else None

    def load_scan_results(self, scan_id: int) -> List[Dict]:
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT * FROM results WHERE scan_id = ? ORDER BY port ASC",
            (scan_id,),
        )
        rows = cursor.fetchall()
        return [self._row_to_result(row) for row in rows]

    def get_open_ports(self, scan_id: int) -> List[int]:
        cursor = self.connection.cursor()
        cursor.execute(
            "SELECT port FROM results WHERE scan_id = ? AND status = 'open' ORDER BY port ASC",
            (scan_id,),
        )
        return [row["port"] for row in cursor.fetchall()]

    def compare_scans(self, scan_id_1: int, scan_id_2: int) -> Dict[str, List[int]]:
        scan1 = self.load_scan(scan_id_1)
        scan2 = self.load_scan(scan_id_2)

        if not scan1 or not scan2:
            return {"new_open": [], "closed": [], "same": []}

        results1 = {result["port"]: result["status"] for result in scan1["results"]}
        results2 = {result["port"]: result["status"] for result in scan2["results"]}

        new_open = [port for port, status in results2.items() if status == "open" and results1.get(port) != "open"]
        closed = [port for port, status in results2.items() if status == "closed" and results1.get(port) == "open"]
        same = [port for port in results1.keys() if port in results2 and results1[port] == results2[port]]

        return {
            "new_open": sorted(new_open),
            "closed": sorted(closed),
            "same": sorted(same),
        }

    def delete_scan(self, scan_id: int) -> bool:
        cursor = self.connection.cursor()
        cursor.execute("DELETE FROM scans WHERE id = ?", (scan_id,))
        self.connection.commit()
        return cursor.rowcount > 0

    def get_scan_stats(self) -> Dict[str, int]:
        cursor = self.connection.cursor()
        cursor.execute("SELECT COUNT(*) FROM scans")
        total_scans = cursor.fetchone()[0]

        cursor.execute("SELECT COUNT(*) FROM results WHERE status = 'open'")
        total_open_ports = cursor.fetchone()[0]

        return {
            "total_scans": total_scans,
            "total_open_ports": total_open_ports,
        }

    def close(self) -> None:
        self.connection.close()
