# app/db/queries.py
from typing import List, Optional, Dict, Any
from app.db.init_db import get_connection


# -------------------------------
# Goals (Цели)
# -------------------------------

def list_goals(status: Optional[str] = None) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    if status:
        cur.execute("SELECT * FROM goals WHERE status = ? ORDER BY id DESC", (status,))
    else:
        cur.execute("SELECT * FROM goals ORDER BY id DESC")
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


def get_goal(goal_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM goals WHERE id = ?", (goal_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def create_goal(title: str, description: Optional[str]) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO goals (title, description, status) VALUES (?, ?, 'active')",
        (title, description)
    )
    conn.commit()
    gid = cur.lastrowid
    conn.close()
    return gid


def update_goal(goal_id: int, title: str, description: Optional[str]) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE goals SET title = ?, description = ? WHERE id = ?",
        (title, description, goal_id)
    )
    conn.commit()
    updated = cur.rowcount > 0
    conn.close()
    return updated


def archive_goal(goal_id: int) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE goals SET status = 'archived', archived_at = DATE('now') WHERE id = ?",
        (goal_id,)
    )
    conn.commit()
    updated = cur.rowcount > 0
    conn.close()
    return updated


def delete_goal(goal_id: int) -> bool:
    # При удалении цели удаляются и записи прогресса (ON DELETE CASCADE)
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM goals WHERE id = ?", (goal_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted


# -------------------------------
# Progress (Прогресс по целям)
# -------------------------------

def list_progress(goal_id: int) -> List[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "SELECT * FROM progress_entries WHERE goal_id = ? ORDER BY entry_date ASC, id ASC",
        (goal_id,)
    )
    rows = [dict(row) for row in cur.fetchall()]
    conn.close()
    return rows


def get_progress(entry_id: int) -> Optional[Dict[str, Any]]:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM progress_entries WHERE id = ?", (entry_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None


def add_progress(goal_id: int, entry_date: str, content: str) -> int:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO progress_entries (goal_id, entry_date, content) VALUES (?, ?, ?)",
        (goal_id, entry_date, content)
    )
    conn.commit()
    pid = cur.lastrowid
    conn.close()
    return pid


def update_progress(entry_id: int, content: str, entry_date: str) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        "UPDATE progress_entries SET content = ?, entry_date = ? WHERE id = ?",
        (content, entry_date, entry_id)
    )
    conn.commit()
    updated = cur.rowcount > 0
    conn.close()
    return updated


def delete_progress(entry_id: int) -> bool:
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM progress_entries WHERE id = ?", (entry_id,))
    conn.commit()
    deleted = cur.rowcount > 0
    conn.close()
    return deleted
