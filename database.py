"""SQLite storage for past results. Resume text is never saved."""
import sqlite3
from contextlib import closing

DB_PATH = "history.db"


def _connect(path):
    conn = sqlite3.connect(path)
    conn.execute("""CREATE TABLE IF NOT EXISTS analyses (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        created_at TEXT DEFAULT CURRENT_TIMESTAMP,
        score INTEGER NOT NULL,
        matched TEXT NOT NULL,
        missing TEXT NOT NULL)""")
    return conn


def save_result(result, path=DB_PATH):
    with closing(_connect(path)) as conn, conn:
        conn.execute(
            "INSERT INTO analyses (score, matched, missing) VALUES (?, ?, ?)",
            (result["score"], ", ".join(result["matched"]), ", ".join(result["missing"])),
        )


def get_history(limit=10, path=DB_PATH):
    with closing(_connect(path)) as conn:
        conn.row_factory = sqlite3.Row
        rows = conn.execute(
            "SELECT created_at, score, matched, missing FROM analyses ORDER BY id DESC LIMIT ?",
            (limit,),
        )
        return [dict(row) for row in rows]
