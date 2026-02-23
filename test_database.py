import sqlite3
import os
import pytest

DB_PATH = os.path.join(os.path.dirname(__file__), "volunteer_scheduler.db")

def test_database_exists():
    assert os.path.exists(DB_PATH)

def test_tables_exist():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    tables = [
        "volunteers",
        "admins",
        "weeks",
        "shifts",
        "shift_requests",
        "change_requests"
    ]

    for table in tables:
        cursor.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{table}'")
        assert cursor.fetchone() is not None, f"Table {table} missing"

    conn.close()

def test_seed_admin_exists():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM admins LIMIT 1")
    result = cursor.fetchone()

    assert result is not None, "No admin account found"

    conn.close()