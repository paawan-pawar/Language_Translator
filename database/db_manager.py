"""
database/db_manager.py
SQLite database manager for the translation system.
Tables: users, translation_history, language_logs
"""

import sqlite3
import os

DB_PATH = os.path.join(os.path.dirname(__file__), "translations.db")


class DatabaseManager:
    def __init__(self):
        self.db_path = DB_PATH

    def _connect(self):
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    def initialize_tables(self):
        """Create all tables if they don't already exist."""
        conn = self._connect()
        cur = conn.cursor()

        # Users table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                username    TEXT NOT NULL UNIQUE,
                email       TEXT,
                created_at  TEXT DEFAULT (datetime('now'))
            )
        """)

        # Translation history
        cur.execute("""
            CREATE TABLE IF NOT EXISTS translation_history (
                id              INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id         INTEGER DEFAULT 1,
                src_lang        TEXT,
                tgt_lang        TEXT,
                src_text        TEXT,
                translated_text TEXT,
                confidence      REAL DEFAULT 1.0,
                model           TEXT,
                created_at      TEXT DEFAULT (datetime('now')),
                FOREIGN KEY(user_id) REFERENCES users(id)
            )
        """)

        # Language logs — tracks most used pairs
        cur.execute("""
            CREATE TABLE IF NOT EXISTS language_logs (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                src_lang    TEXT,
                tgt_lang    TEXT,
                pair        TEXT,
                count       INTEGER DEFAULT 1,
                last_used   TEXT DEFAULT (datetime('now'))
            )
        """)

        # Default guest user
        cur.execute("""
            INSERT OR IGNORE INTO users (id, username, email)
            VALUES (1, 'Guest', 'guest@linguaai.app')
        """)

        conn.commit()
        conn.close()

    def save_translation(self, user_id, src_lang, tgt_lang,
                         src_text, translated_text, confidence, model):
        conn = self._connect()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO translation_history
            (user_id, src_lang, tgt_lang, src_text, translated_text, confidence, model)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, src_lang, tgt_lang, src_text, translated_text, confidence, model))

        pair = f"{src_lang}-{tgt_lang}"
        cur.execute("SELECT id FROM language_logs WHERE pair=?", (pair,))
        row = cur.fetchone()
        if row:
            cur.execute(
                "UPDATE language_logs SET count=count+1, last_used=datetime('now') WHERE id=?",
                (row["id"],),
            )
        else:
            cur.execute(
                "INSERT INTO language_logs (src_lang, tgt_lang, pair) VALUES (?,?,?)",
                (src_lang, tgt_lang, pair),
            )
        conn.commit()
        conn.close()

    def clear_history(self):
        conn = self._connect()
        conn.execute("DELETE FROM translation_history")
        conn.execute("DELETE FROM language_logs")
        conn.commit()
        conn.close()

    def get_history(self, limit=100):
        conn = self._connect()
        rows = conn.execute("""
            SELECT h.id, u.username, h.src_lang, h.tgt_lang,
                   h.src_text, h.translated_text, h.confidence,
                   h.model, h.created_at
            FROM translation_history h
            LEFT JOIN users u ON h.user_id = u.id
            ORDER BY h.created_at DESC LIMIT ?
        """, (limit,)).fetchall()
        conn.close()
        return [tuple(r) for r in rows]

    def get_statistics(self):
        conn = self._connect()
        cur = conn.cursor()
        total    = cur.execute("SELECT COUNT(*) FROM translation_history").fetchone()[0]
        langs    = cur.execute("SELECT COUNT(DISTINCT tgt_lang) FROM translation_history").fetchone()[0]
        today    = cur.execute("SELECT COUNT(*) FROM translation_history WHERE DATE(created_at)=DATE('now')").fetchone()[0]
        avg_conf = cur.execute("SELECT AVG(confidence)*100 FROM translation_history").fetchone()[0] or 0.0
        conn.close()
        return {"total": total, "langs": langs, "today": today, "avg_conf": avg_conf}

    def get_translations_over_time(self):
        conn = self._connect()
        rows = conn.execute("""
            SELECT DATE(created_at) as dt, COUNT(*) as cnt
            FROM translation_history GROUP BY dt ORDER BY dt
        """).fetchall()
        conn.close()
        return [(r["dt"], r["cnt"]) for r in rows]

    def get_language_distribution(self):
        conn = self._connect()
        rows = conn.execute("""
            SELECT tgt_lang, COUNT(*) as cnt
            FROM translation_history GROUP BY tgt_lang ORDER BY cnt DESC
        """).fetchall()
        conn.close()
        return [(r["tgt_lang"].upper(), r["cnt"]) for r in rows]

    def get_model_usage(self):
        conn = self._connect()
        rows = conn.execute("""
            SELECT model, COUNT(*) as cnt
            FROM translation_history WHERE model IS NOT NULL
            GROUP BY model ORDER BY cnt DESC
        """).fetchall()
        conn.close()
        return [(r["model"], r["cnt"]) for r in rows]
