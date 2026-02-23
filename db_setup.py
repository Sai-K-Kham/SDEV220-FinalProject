import sqlite3
import os

os.chdir(os.path.dirname(os.path.abspath(__file__)))

DB_PATH = "scheduler.db"

def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # USER PROFILES
    cur.execute("""
    CREATE TABLE IF NOT EXISTS user_profiles (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        first_name TEXT NOT NULL,
        last_name TEXT NOT NULL,
        username TEXT UNIQUE NOT NULL,
        address TEXT NOT NULL,
        phone TEXT NOT NULL,
        password TEXT NOT NULL
    );
    """)

    # WEEKS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS weeks (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        week_start TEXT NOT NULL,
        finalization_deadline TEXT NOT NULL
    );
    """)

    # SITES
    cur.execute("""
    CREATE TABLE IF NOT EXISTS sites (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        site_name TEXT NOT NULL
    );
    """)

    # SHIFTS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS shifts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        week_id INTEGER NOT NULL,
        site_id INTEGER NOT NULL,
        date TEXT NOT NULL,
        start_time TEXT NOT NULL,
        end_time TEXT NOT NULL,
        max_volunteers INTEGER NOT NULL,
        FOREIGN KEY (week_id) REFERENCES weeks(id),
        FOREIGN KEY (site_id) REFERENCES sites(id)
    );
    """)

    # SHIFT SIGNUPS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS shift_signups (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        shift_id INTEGER NOT NULL,
        volunteer_id INTEGER NOT NULL,
        status TEXT NOT NULL,
        FOREIGN KEY (shift_id) REFERENCES shifts(id),
        FOREIGN KEY (volunteer_id) REFERENCES user_profiles(id)
    );
    """)

    # CHANGE REQUESTS
    cur.execute("""
    CREATE TABLE IF NOT EXISTS change_requests (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        volunteer_id INTEGER NOT NULL,
        change_type TEXT NOT NULL,
        from_shift_id INTEGER NOT NULL,
        to_shift_id INTEGER,
        new_start_time TEXT,
        new_end_time TEXT,
        reason TEXT,
        status TEXT NOT NULL,
        FOREIGN KEY (volunteer_id) REFERENCES user_profiles(id),
        FOREIGN KEY (from_shift_id) REFERENCES shifts(id),
        FOREIGN KEY (to_shift_id) REFERENCES shifts(id)
    );
    """)

    # WEEKLY HOURS (now used by API)
    cur.execute("""
    CREATE TABLE IF NOT EXISTS weekly_hours (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        volunteer_id INTEGER NOT NULL,
        week_id INTEGER NOT NULL,
        total_hours REAL NOT NULL,
        FOREIGN KEY (volunteer_id) REFERENCES user_profiles(id),
        FOREIGN KEY (week_id) REFERENCES weeks(id)
    );
    """)

    # SEED SITES
    cur.execute("SELECT COUNT(*) FROM sites")
    if cur.fetchone()[0] == 0:
        cur.executemany(
            "INSERT INTO sites (site_name) VALUES (?)",
            [
                ("Main Building",),
                ("Driver - Pickup",),
                ("Driver - Dropoff to Appointments",),
                ("Driver - Dropoff to Home",),
                ("Driver - Pickup from Appointments",)
            ]
        )

    conn.commit()
    conn.close()


if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    init_db()
    print("Database initialized successfully.")