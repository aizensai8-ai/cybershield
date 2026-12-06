"""
database.py - saves check history and quiz scores in a small local file.

Uses SQLite, which is built into Python. The file is instance/cybershield.db
on this laptop only. Nothing is sent anywhere.
"""

import sqlite3
from contextlib import contextmanager
from pathlib import Path

DB_PATH = Path(__file__).parent / "instance" / "cybershield.db"


@contextmanager
def connect():
    """Open the database, save changes, and always close it afterwards."""
    DB_PATH.parent.mkdir(exist_ok=True)
    con = sqlite3.connect(DB_PATH)
    con.row_factory = sqlite3.Row
    try:
        yield con
        con.commit()
    finally:
        con.close()


def init_db():
    with connect() as con:
        con.executescript("""
            CREATE TABLE IF NOT EXISTS checks (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                url        TEXT NOT NULL,
                owner      TEXT,
                verdict    TEXT NOT NULL,
                risk       INTEGER NOT NULL,
                created_at TEXT DEFAULT (datetime('now', 'localtime'))
            );
            CREATE TABLE IF NOT EXISTS quiz_attempts (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                name       TEXT,
                score      INTEGER NOT NULL,
                total      INTEGER NOT NULL,
                created_at TEXT DEFAULT (datetime('now', 'localtime'))
            );
        """)


def save_check(result):
    with connect() as con:
        con.execute("INSERT INTO checks (url, owner, verdict, risk) VALUES (?, ?, ?, ?)",
                    (result["url"][:2000], result["owner"], result["verdict"], result["risk"]))


def save_quiz(name, score, total):
    with connect() as con:
        con.execute("INSERT INTO quiz_attempts (name, score, total) VALUES (?, ?, ?)",
                    ((name or "Anonymous")[:40], score, total))


def stats():
    with connect() as con:
        by_verdict = {r["verdict"]: r["n"] for r in con.execute(
            "SELECT verdict, COUNT(*) AS n FROM checks GROUP BY verdict")}
        recent = [dict(r) for r in con.execute(
            "SELECT url, owner, verdict, risk, created_at FROM checks ORDER BY id DESC LIMIT 15")]
        q = con.execute("SELECT COUNT(*) AS n, AVG(100.0 * score / total) AS avg FROM quiz_attempts").fetchone()
        top = [dict(r) for r in con.execute(
            "SELECT name, score, total, created_at FROM quiz_attempts "
            "ORDER BY 1.0 * score / total DESC, id ASC LIMIT 5")]
    return {
        "total": sum(by_verdict.values()),
        "by_verdict": by_verdict,
        "recent": recent,
        "quiz_count": q["n"],
        "quiz_avg": round(q["avg"] or 0),
        "quiz_top": top,
    }


def clear_history():
    with connect() as con:
        con.execute("DELETE FROM checks")
        con.execute("DELETE FROM quiz_attempts")
