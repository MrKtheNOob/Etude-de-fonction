import os
import sqlite3
from contextlib import closing

from dotenv import load_dotenv

load_dotenv()

# Path to the SQLite file; override with DB_PATH (e.g. a mounted volume in Docker)
DB_PATH = os.getenv("DB_PATH", "feedback.db")
TIMEOUT = 10


def connect_to_db() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH, timeout=TIMEOUT)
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


def insert_feedback(answer: str, suggestion: str) -> None:
    if len(suggestion) == 0:
        suggestion = "None"
    with closing(connect_to_db()) as connection, connection:
        connection.execute(
            "INSERT INTO feedback (answer, suggestion) VALUES (?, ?)",
            (answer, suggestion),
        )


init_db()
