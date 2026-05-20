-- ═══════════════════════════════════════════════════════════════
--  LinguaAI Database Schema
--  Engine: SQLite 3
-- ═══════════════════════════════════════════════════════════════

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    username    TEXT    NOT NULL UNIQUE,
    email       TEXT,
    created_at  TEXT    DEFAULT (datetime('now'))
);

-- Translation history table
CREATE TABLE IF NOT EXISTS translation_history (
    id              INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id         INTEGER DEFAULT 1,
    src_lang        TEXT,           -- e.g. 'en', 'hi'
    tgt_lang        TEXT,           -- e.g. 'fr', 'de'
    src_text        TEXT,
    translated_text TEXT,
    confidence      REAL DEFAULT 1.0,
    model           TEXT,           -- e.g. 'MarianMT (opus-mt-en-fr)'
    created_at      TEXT DEFAULT (datetime('now')),
    FOREIGN KEY(user_id) REFERENCES users(id)
);

-- Language usage logs
CREATE TABLE IF NOT EXISTS language_logs (
    id          INTEGER PRIMARY KEY AUTOINCREMENT,
    src_lang    TEXT,
    tgt_lang    TEXT,
    pair        TEXT    UNIQUE,     -- e.g. 'en-fr'
    count       INTEGER DEFAULT 1,
    last_used   TEXT    DEFAULT (datetime('now'))
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_history_user    ON translation_history(user_id);
CREATE INDEX IF NOT EXISTS idx_history_date    ON translation_history(created_at);
CREATE INDEX IF NOT EXISTS idx_history_langs   ON translation_history(src_lang, tgt_lang);
CREATE INDEX IF NOT EXISTS idx_logs_pair       ON language_logs(pair);

-- Sample data
INSERT OR IGNORE INTO users (id, username, email)
VALUES (1, 'Guest', 'guest@linguaai.app');
