"""SQLite analytics database for lead tracking and activity logging."""

import sqlite3
import os
from datetime import datetime, timedelta
from typing import Optional


class AnalyticsDB:
    SCHEMA = """
    CREATE TABLE IF NOT EXISTS leads (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        linkedin_url TEXT UNIQUE NOT NULL,
        name TEXT,
        title TEXT,
        company TEXT,
        status TEXT DEFAULT 'new',
        date_added TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        date_contacted TIMESTAMP,
        connection_sent BOOLEAN DEFAULT 0,
        connection_accepted BOOLEAN DEFAULT 0,
        follow_up_1_sent BOOLEAN DEFAULT 0,
        follow_up_2_sent BOOLEAN DEFAULT 0,
        follow_up_3_sent BOOLEAN DEFAULT 0,
        last_activity TIMESTAMP,
        UNIQUE(linkedin_url)
    );

    CREATE TABLE IF NOT EXISTS activities (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        lead_id INTEGER REFERENCES leads(id),
        action_type TEXT NOT NULL,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        details TEXT
    );

    CREATE TABLE IF NOT EXISTS research_outputs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        run_date DATE,
        output_type TEXT,
        file_path TEXT,
        summary TEXT
    );

    CREATE TABLE IF NOT EXISTS agent_state (
        key TEXT PRIMARY KEY,
        value TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );
    """

    def __init__(self, db_path: str = "./data/linkedin_agent.db"):
        self.db_path = db_path
        os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_db()

    def _init_db(self):
        with sqlite3.connect(self.db_path) as conn:
            conn.executescript(self.SCHEMA)

    def add_lead(self, linkedin_url: str, name: str = "", title: str = "", company: str = "") -> int:
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.execute(
                """INSERT OR IGNORE INTO leads (linkedin_url, name, title, company)
                   VALUES (?, ?, ?, ?)""",
                (linkedin_url, name, title, company)
            )
            if cursor.rowcount == 0:
                result = conn.execute(
                    "SELECT id FROM leads WHERE linkedin_url = ?", (linkedin_url,)
                ).fetchone()
                return result[0]
            return cursor.lastrowid

    def get_lead(self, lead_id: int) -> Optional[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM leads WHERE id = ?", (lead_id,)).fetchone()
            return dict(row) if row else None

    def get_lead_by_url(self, linkedin_url: str) -> Optional[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            row = conn.execute("SELECT * FROM leads WHERE linkedin_url = ?", (linkedin_url,)).fetchone()
            return dict(row) if row else None

    def update_lead_status(self, lead_id: int, status: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE leads SET status = ?, date_contacted = ? WHERE id = ?",
                (status, datetime.now().isoformat(), lead_id)
            )

    def mark_connection_sent(self, lead_id: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE leads SET connection_sent = 1, status = 'pending', date_contacted = ? WHERE id = ?",
                (datetime.now().isoformat(), lead_id)
            )

    def mark_connection_accepted(self, lead_id: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "UPDATE leads SET connection_accepted = 1, status = 'accepted' WHERE id = ?",
                (lead_id,)
            )

    def mark_follow_up_sent(self, lead_id: int, stage: int):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                f"UPDATE leads SET follow_up_{stage}_sent = 1, last_activity = ? WHERE id = ?",
                (datetime.now().isoformat(), lead_id)
            )

    def log_activity(self, lead_id: int, action_type: str, details: str = ""):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO activities (lead_id, action_type, details) VALUES (?, ?, ?)",
                (lead_id, action_type, details)
            )

    def get_activities_for_lead(self, lead_id: int) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute(
                "SELECT * FROM activities WHERE lead_id = ? ORDER BY timestamp DESC",
                (lead_id,)
            ).fetchall()
            return [dict(r) for r in rows]

    def get_stats(self) -> dict:
        with sqlite3.connect(self.db_path) as conn:
            total = conn.execute("SELECT COUNT(*) as total FROM leads").fetchone()[0]
            pending = conn.execute("SELECT COUNT(*) FROM leads WHERE status = 'pending'").fetchone()[0]
            accepted = conn.execute("SELECT COUNT(*) FROM leads WHERE status = 'accepted'").fetchone()[0]
            rejected = conn.execute("SELECT COUNT(*) FROM leads WHERE status = 'rejected'").fetchone()[0]
            acceptance_rate = round(accepted / max(pending + accepted, 1) * 100, 1)
            return {
                "total_leads": total,
                "pending": pending,
                "accepted": accepted,
                "rejected": rejected,
                "acceptance_rate": acceptance_rate
            }

    def get_daily_volume(self, days: int = 30) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            rows = conn.execute("""
                SELECT DATE(date_contacted) as date, COUNT(*) as count
                FROM leads
                WHERE date_contacted IS NOT NULL
                  AND date_contacted >= ?
                GROUP BY DATE(date_contacted)
                ORDER BY date DESC
            """, ((datetime.now() - timedelta(days=days)).isoformat(),)).fetchall()
            return [dict(r) for r in rows]

    def get_recent_leads(self, limit: int = 50, status: str = None) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            if status:
                rows = conn.execute(
                    "SELECT * FROM leads WHERE status = ? ORDER BY date_contacted DESC LIMIT ?",
                    (status, limit)
                ).fetchall()
            else:
                rows = conn.execute(
                    "SELECT * FROM leads ORDER BY date_contacted DESC LIMIT ?"
                ).fetchall()
            return [dict(r) for r in rows]

    def get_pending_follow_ups(self, stage: int, days_after_acceptance: int) -> list[dict]:
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cutoff = (datetime.now() - timedelta(days=days_after_acceptance)).isoformat()
            rows = conn.execute(f"""
                SELECT * FROM leads
                WHERE status = 'accepted'
                  AND connection_accepted = 1
                  AND follow_up_{stage}_sent = 0
                  AND last_activity <= ?
                ORDER BY last_activity ASC
            """, (cutoff,)).fetchall()
            return [dict(r) for r in rows]

    def save_research_output(self, output_type: str, file_path: str, summary: str = ""):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT INTO research_outputs (run_date, output_type, file_path, summary) VALUES (?, ?, ?, ?)",
                (datetime.now().date().isoformat(), output_type, file_path, summary)
            )

    def get_agent_state(self, key: str) -> Optional[str]:
        with sqlite3.connect(self.db_path) as conn:
            row = conn.execute(
                "SELECT value FROM agent_state WHERE key = ?", (key,)
            ).fetchone()
            return row[0] if row else None

    def set_agent_state(self, key: str, value: str):
        with sqlite3.connect(self.db_path) as conn:
            conn.execute(
                "INSERT OR REPLACE INTO agent_state (key, value, updated_at) VALUES (?, ?, ?)",
                (key, value, datetime.now().isoformat())
            )