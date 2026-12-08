"""Local SQLite audit history."""
from datetime import datetime, timezone
from pathlib import Path
import json
import sqlite3
from typing import Any


class EpisodicCrypt:
    def __init__(self, db_path: str) -> None:
        self.db_path = db_path
        path = Path(db_path)
        if path.parent != Path("."):
            path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path, timeout=5)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS audits (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT NOT NULL,
                target TEXT NOT NULL,
                entropy_score INTEGER NOT NULL,
                findings_count INTEGER NOT NULL,
                findings_json TEXT NOT NULL
            )""")

    def record(self, report: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO audits(timestamp,target,entropy_score,findings_count,findings_json) VALUES(?,?,?,?,?)",
                (datetime.now(timezone.utc).isoformat(timespec="seconds"), report["target"], report["entropy_score"], len(report["findings"]), json.dumps(report["findings"], ensure_ascii=False)),
            )

    def recent(self, limit: int = 12) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute("SELECT id,timestamp,target,entropy_score,findings_count FROM audits ORDER BY id DESC LIMIT ?", (limit,)).fetchall()
        return [dict(row) for row in rows]
