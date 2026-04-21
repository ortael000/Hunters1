import json
import sqlite3
from pathlib import Path
from typing import Any, Dict, Optional

DB_PATH = Path(__file__).resolve().parent.parent / "combat.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    conn = get_conn()
    try:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS combat_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                state_json TEXT NOT NULL,
                status TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT (datetime('now')),
                updated_at TEXT NOT NULL DEFAULT (datetime('now'))
            )
            """
        )
        conn.commit()
    finally:
        conn.close()


def create_session(state: Dict[str, Any], status: str = "active") -> int:
    conn = get_conn()
    try:
        cur = conn.execute(
            """
            INSERT INTO combat_sessions (state_json, status)
            VALUES (?, ?)
            """,
            (json.dumps(state), status),
        )
        conn.commit()
        return int(cur.lastrowid)
    finally:
        conn.close()


def get_session(session_id: int) -> Optional[Dict[str, Any]]:
    conn = get_conn()
    try:
        row = conn.execute(
            "SELECT id, state_json, status, created_at, updated_at FROM combat_sessions WHERE id = ?",
            (session_id,),
        ).fetchone()
        if not row:
            return None
        return {
            "id": int(row["id"]),
            "state": json.loads(row["state_json"]),
            "status": row["status"],
            "created_at": row["created_at"],
            "updated_at": row["updated_at"],
        }
    finally:
        conn.close()


def update_session(session_id: int, state: Dict[str, Any], status: str) -> None:
    conn = get_conn()
    try:
        conn.execute(
            """
            UPDATE combat_sessions
            SET state_json = ?, status = ?, updated_at = datetime('now')
            WHERE id = ?
            """,
            (json.dumps(state), status, session_id),
        )
        conn.commit()
    finally:
        conn.close()
