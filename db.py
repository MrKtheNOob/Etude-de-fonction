import json
import logging
import os
import sqlite3
from contextlib import closing, contextmanager

from dotenv import load_dotenv

load_dotenv()

# Path to the SQLite file; override with DB_PATH (e.g. a mounted volume in Docker)
DB_PATH = os.getenv("DB_PATH", "feedback.db")
TIMEOUT = 10


def connect_to_db(timeout=TIMEOUT) -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH, timeout=timeout)
    connection.row_factory = sqlite3.Row  # rows behave like dicts
    return connection


def init_db() -> None:
    with closing(connect_to_db()) as connection, connection:
        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS feedback (
                id         INTEGER PRIMARY KEY AUTOINCREMENT,
                answer     TEXT NOT NULL,
                suggestion TEXT NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


        connection.execute(
            """
            CREATE TABLE IF NOT EXISTS calculation_logs (
                id         INTEGER PRIMARY KEY,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                kind       TEXT NOT NULL,
                inputs     TEXT NOT NULL,
                outcome    TEXT NOT NULL,
                error_type TEXT
            )
            """
        )


@contextmanager
def log_calculation(kind: str, **inputs: str):
    """Record one attempt, preserving the calculation's return value or exception."""
    error_type = None
    try:
        yield
    except Exception as exc:
        error_type = type(exc).__name__
        raise
    finally:
        try:
            # A locked database should not hold up the calculator.
            with closing(connect_to_db(timeout=0.1)) as connection, connection:
                connection.execute(
                    """INSERT INTO calculation_logs (kind, inputs, outcome, error_type)
                       VALUES (?, ?, ?, ?)""",
                    (kind, json.dumps(inputs, ensure_ascii=False),
                     "error" if error_type else "success", error_type),
                )
        except sqlite3.Error:
            logging.getLogger(__name__).warning("Could not save calculation log", exc_info=True)


def insert_feedback(answer: str, suggestion: str) -> None:
    if len(suggestion) == 0:
        suggestion = "None"
    with closing(connect_to_db()) as connection, connection:
        connection.execute(
            "INSERT INTO feedback (answer, suggestion) VALUES (?, ?)",
            (answer, suggestion),
        )


init_db()
