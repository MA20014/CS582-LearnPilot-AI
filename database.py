
"""SQLite persistence for LearnPilot AI."""

import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "learnpilot.db"


def connect():
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    with connect() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS quiz_results (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student TEXT NOT NULL,
                topic TEXT NOT NULL,
                quiz_type TEXT NOT NULL,
                score REAL NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS decisions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student TEXT NOT NULL,
                topic TEXT NOT NULL,
                quiz_score REAL NOT NULL,
                difficulty TEXT NOT NULL,
                next_action TEXT NOT NULL,
                reason TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)


def save_result(student, topic, quiz_type, score):
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO quiz_results
                (student, topic, quiz_type, score)
            VALUES (?, ?, ?, ?)
            """,
            (student, topic, quiz_type, float(score)),
        )


def save_decision(student, topic, score, decision):
    with connect() as conn:
        conn.execute(
            """
            INSERT INTO decisions
                (student, topic, quiz_score,
                 difficulty, next_action, reason)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (
                student,
                topic,
                float(score),
                decision["difficulty"],
                decision["next_action"],
                decision["reason"],
            ),
        )


def get_results(student):
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM quiz_results
            WHERE student = ?
            ORDER BY id DESC
            """,
            (student,),
        ).fetchall()
    return [dict(row) for row in rows]


def get_decisions(student):
    with connect() as conn:
        rows = conn.execute(
            """
            SELECT * FROM decisions
            WHERE student = ?
            ORDER BY id DESC
            """,
            (student,),
        ).fetchall()
    return [dict(row) for row in rows]


def latest_score(student, topic):
    with connect() as conn:
        row = conn.execute(
            """
            SELECT score FROM quiz_results
            WHERE student = ? AND topic = ?
            ORDER BY id DESC LIMIT 1
            """,
            (student, topic),
        ).fetchone()

    return float(row["score"]) if row else None


init_db()
