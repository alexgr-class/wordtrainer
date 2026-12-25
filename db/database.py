from contextlib import contextmanager
from pathlib import Path
import sqlite3
import threading
from typing import Any, Iterable, Optional

from config import DEFAULT_DAILY_NEW_LIMIT, DEFAULT_LANGUAGES, SCHEMA_PATH


class Database:
    def __init__(self, db_path: str | Path):
        self.db_path = str(db_path)
        self._local = threading.local()

    def get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        return conn

    def _active_connection(self) -> Optional[sqlite3.Connection]:
        return getattr(self._local, "conn", None)

    @contextmanager
    def transaction(self):
        existing = self._active_connection()
        if existing is not None:
            yield existing
            return

        conn = self.get_connection()
        self._local.conn = conn
        try:
            conn.execute("BEGIN;")
            yield conn
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            self._local.conn = None
            conn.close()

    def query(self, sql: str, params: tuple[Any, ...] = ()) -> list[dict[str, Any]]:
        active = self._active_connection()
        if active is not None:
            cur = active.execute(sql, params)
            return [dict(row) for row in cur.fetchall()]

        conn = self.get_connection()
        try:
            cur = conn.execute(sql, params)
            return [dict(row) for row in cur.fetchall()]
        finally:
            conn.close()

    def query_one(self, sql: str, params: tuple[Any, ...] = ()) -> Optional[dict[str, Any]]:
        active = self._active_connection()
        if active is not None:
            cur = active.execute(sql, params)
            row = cur.fetchone()
            return dict(row) if row is not None else None

        conn = self.get_connection()
        try:
            cur = conn.execute(sql, params)
            row = cur.fetchone()
            return dict(row) if row is not None else None
        finally:
            conn.close()

    def execute(self, sql: str, params: tuple[Any, ...] = ()) -> int:
        active = self._active_connection()
        if active is not None:
            cur = active.execute(sql, params)
            return cur.lastrowid

        conn = self.get_connection()
        try:
            cur = conn.execute(sql, params)
            conn.commit()
            return cur.lastrowid
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def executemany(self, sql: str, params_list: Iterable[tuple[Any, ...]]) -> None:
        active = self._active_connection()
        if active is not None:
            active.executemany(sql, params_list)
            return

        conn = self.get_connection()
        try:
            conn.executemany(sql, params_list)
            conn.commit()
        except Exception:
            conn.rollback()
            raise
        finally:
            conn.close()

    def init_db(self, schema_path: Path = SCHEMA_PATH) -> None:
        schema_sql = Path(schema_path).read_text(encoding="utf-8")
        conn = self.get_connection()
        try:
            conn.executescript(schema_sql)
            conn.commit()
        finally:
            conn.close()

        with self.transaction():
            existing_langs = self.query_one("SELECT COUNT(*) AS cnt FROM languages")
            if existing_langs["cnt"] == 0:
                self.executemany(
                    "INSERT INTO languages (name) VALUES (?)",
                    [(name,) for name in DEFAULT_LANGUAGES],
                )

            en = self.query_one("SELECT id FROM languages WHERE name = ?", ("английский",))
            if en is None:
                en = self.query_one("SELECT id FROM languages ORDER BY id LIMIT 1")

            if self.query_one("SELECT value FROM settings WHERE key = 'current_language_id'") is None and en:
                self.execute(
                    "INSERT INTO settings (key, value) VALUES ('current_language_id', ?)",
                    (str(en["id"]),),
                )

            if self.query_one("SELECT value FROM settings WHERE key = 'daily_new_limit'") is None:
                self.execute(
                    "INSERT INTO settings (key, value) VALUES ('daily_new_limit', ?)",
                    (str(DEFAULT_DAILY_NEW_LIMIT),),
                )

            if self.query_one("SELECT value FROM settings WHERE key = 'demo_prompt_dismissed'") is None:
                self.execute(
                    "INSERT INTO settings (key, value) VALUES ('demo_prompt_dismissed', '0')"
                )

    def get_setting(self, key: str, default: Optional[str] = None) -> Optional[str]:
        row = self.query_one("SELECT value FROM settings WHERE key = ?", (key,))
        return row["value"] if row is not None else default

    def set_setting(self, key: str, value: str) -> None:
        self.execute(
            "INSERT INTO settings (key, value) VALUES (?, ?) "
            "ON CONFLICT(key) DO UPDATE SET value = excluded.value",
            (key, str(value)),
        )
