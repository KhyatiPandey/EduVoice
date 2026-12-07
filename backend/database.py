import os
import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = Path(os.getenv("DATABASE_PATH", str(BASE_DIR / "college.db")))


def get_connection():
    connection = sqlite3.connect(DB_PATH, timeout=15)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database():
    """Create missing tables and safely migrate the existing database."""
    with get_connection() as connection:
        connection.execute("""CREATE TABLE IF NOT EXISTS timetable (
            id INTEGER PRIMARY KEY AUTOINCREMENT, day TEXT, subject TEXT, time TEXT
        )""")
        connection.execute("""CREATE TABLE IF NOT EXISTS exams (
            id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, date TEXT, time TEXT
        )""")
        connection.execute("""CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT, subject TEXT, deadline TEXT
        )""")
        connection.execute("""CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT, code TEXT, name TEXT, faculty TEXT
        )""")
        connection.execute("""CREATE TABLE IF NOT EXISTS notices (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT UNIQUE, details TEXT, date TEXT
        )""")
        columns = {row[1] for row in connection.execute("PRAGMA table_info(notices)")}
        if "is_archived" not in columns:
            connection.execute("ALTER TABLE notices ADD COLUMN is_archived INTEGER NOT NULL DEFAULT 0")
        connection.execute("CREATE INDEX IF NOT EXISTS idx_notices_archived ON notices(is_archived)")


def _rows(connection, query, params=()):
    return [dict(row) for row in connection.execute(query, params).fetchall()]


def get_college_data():
    """Return active college information for the AI. Archived notices are excluded."""
    with get_connection() as connection:
        return {
            "timetable": _rows(connection, "SELECT day, subject, time FROM timetable ORDER BY id"),
            "exams": _rows(connection, "SELECT subject, date, time FROM exams ORDER BY id"),
            "assignments": _rows(connection, "SELECT subject, deadline FROM assignments ORDER BY id"),
            "subjects": _rows(connection, "SELECT code, name, faculty FROM subjects ORDER BY id"),
            "notices": _rows(connection, "SELECT title, details, date FROM notices WHERE is_archived = 0 ORDER BY id DESC"),
        }


def list_notices(include_archived=False):
    with get_connection() as connection:
        if include_archived:
            return _rows(connection, "SELECT id, title, details, date, is_archived FROM notices ORDER BY id DESC")
        return _rows(connection, "SELECT id, title, details, date, is_archived FROM notices WHERE is_archived = 0 ORDER BY id DESC")


def add_notice(title, details, date):
    with get_connection() as connection:
        cursor = connection.execute(
            "INSERT INTO notices (title, details, date, is_archived) VALUES (?, ?, ?, 0)",
            (title, details, date),
        )
        return cursor.lastrowid


def update_notice(title, details, date):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE notices SET details = ?, date = ? WHERE title = ?",
            (details, date, title),
        )
        return cursor.rowcount


def set_notice_archived(notice_id, archived):
    with get_connection() as connection:
        cursor = connection.execute(
            "UPDATE notices SET is_archived = ? WHERE id = ?",
            (1 if archived else 0, notice_id),
        )
        return cursor.rowcount


if __name__ == "__main__":
    initialize_database()
    data = get_college_data()
    for key, value in data.items():
        print(f"{key}: {len(value)} records")
    print(f"Database: {DB_PATH}")
