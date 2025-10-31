# app/db/init_db.py
import os
import sqlite3

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data.db")


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    conn = get_connection()
    cur = conn.cursor()

    # Таблица целей
    cur.execute("""
    CREATE TABLE IF NOT EXISTS goals (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        status TEXT NOT NULL DEFAULT 'active', -- active | archived
        created_at TEXT NOT NULL DEFAULT (DATE('now')),
        archived_at TEXT
    );
    """)

    # Таблица записей прогресса
    cur.execute("""
    CREATE TABLE IF NOT EXISTS progress_entries (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        goal_id INTEGER NOT NULL,
        entry_date TEXT NOT NULL, -- формат yyyy-MM-dd
        content TEXT NOT NULL,
        created_at TEXT NOT NULL DEFAULT (DATETIME('now')),
        FOREIGN KEY (goal_id) REFERENCES goals(id) ON DELETE CASCADE
    );
    """)

    # Включаем поддержку внешних ключей (важно для каскадного удаления)
    cur.execute("PRAGMA foreign_keys = ON;")

    conn.commit()
    conn.close()
