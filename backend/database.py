import json
import os
from datetime import datetime, timezone

import aiosqlite

from backend.config import settings


def _utcnow() -> str:
    return datetime.now(timezone.utc).isoformat()


async def init_db() -> None:
    os.makedirs(os.path.dirname(settings.database_path) or ".", exist_ok=True)
    async with aiosqlite.connect(settings.database_path) as db:
        await db.executescript(
            """
            CREATE TABLE IF NOT EXISTS sessions (
                id TEXT PRIMARY KEY,
                case_id TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'active',
                notes TEXT NOT NULL DEFAULT '',
                verdict_json TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS messages (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                created_at TEXT NOT NULL,
                FOREIGN KEY (session_id) REFERENCES sessions(id)
            );

            CREATE INDEX IF NOT EXISTS idx_messages_session
                ON messages(session_id);
            """
        )
        await db.commit()


async def create_session(session_id: str, case_id: str) -> dict:
    now = _utcnow()
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            """
            INSERT INTO sessions (id, case_id, status, notes, created_at, updated_at)
            VALUES (?, ?, 'active', '', ?, ?)
            """,
            (session_id, case_id, now, now),
        )
        await db.commit()
    return {"id": session_id, "case_id": case_id, "status": "active", "created_at": now}


async def get_session(session_id: str) -> dict | None:
    async with aiosqlite.connect(settings.database_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            "SELECT * FROM sessions WHERE id = ?", (session_id,)
        ) as cursor:
            row = await cursor.fetchone()
            if not row:
                return None
            result = dict(row)
            if result.get("verdict_json"):
                result["verdict"] = json.loads(result["verdict_json"])
            return result


async def save_message(session_id: str, role: str, content: str) -> None:
    now = _utcnow()
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            """
            INSERT INTO messages (session_id, role, content, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (session_id, role, content, now),
        )
        await db.execute(
            "UPDATE sessions SET updated_at = ? WHERE id = ?",
            (now, session_id),
        )
        await db.commit()


async def get_messages(session_id: str) -> list[dict]:
    async with aiosqlite.connect(settings.database_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT role, content, created_at FROM messages
            WHERE session_id = ? ORDER BY id ASC
            """,
            (session_id,),
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]


async def update_notes(session_id: str, notes: str) -> None:
    now = _utcnow()
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            "UPDATE sessions SET notes = ?, updated_at = ? WHERE id = ?",
            (notes, now, session_id),
        )
        await db.commit()


async def close_session(session_id: str, verdict: dict) -> None:
    now = _utcnow()
    async with aiosqlite.connect(settings.database_path) as db:
        await db.execute(
            """
            UPDATE sessions
            SET status = 'closed', verdict_json = ?, updated_at = ?
            WHERE id = ?
            """,
            (json.dumps(verdict, ensure_ascii=False), now, session_id),
        )
        await db.commit()


async def list_sessions() -> list[dict]:
    async with aiosqlite.connect(settings.database_path) as db:
        db.row_factory = aiosqlite.Row
        async with db.execute(
            """
            SELECT id, case_id, status, created_at, updated_at
            FROM sessions ORDER BY updated_at DESC LIMIT 20
            """
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]
