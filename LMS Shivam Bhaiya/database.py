import sqlite3
import datetime

DB_NAME = "lagviora_lms.db"

def get_conn():
    return sqlite3.connect(DB_NAME)

def today_str():
    return datetime.date.today().strftime("%Y-%m-%d")

def init_db():
    conn = get_conn()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT NOT NULL,                 -- Admin, Trainer, Student
            course TEXT DEFAULT 'All',
            is_approved INTEGER DEFAULT 0,      -- 1 = Allowed, 0 = Blocked
            fee_status TEXT DEFAULT 'Pending'   -- Paid, Pending
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS courses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT UNIQUE NOT NULL,
            duration TEXT DEFAULT '3 Months',
            fee REAL DEFAULT 0,
            max_students INTEGER DEFAULT 50
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS batches (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            batch_name TEXT NOT NULL,
            start_date TEXT NOT NULL,
            timing TEXT,
            capacity INTEGER DEFAULT 30,
            status TEXT DEFAULT 'Upcoming'
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS lectures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            title TEXT NOT NULL,
            file_or_url TEXT NOT NULL,
            uploaded_by TEXT NOT NULL,
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS live_links (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            topic TEXT NOT NULL,
            meeting_url TEXT NOT NULL,
            schedule TEXT,
            created_by TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            role TEXT NOT NULL,
            date TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS assignments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_email TEXT NOT NULL,
            course_name TEXT NOT NULL,
            title TEXT NOT NULL,
            submission_link TEXT,
            marks REAL DEFAULT 0,
            max_marks REAL DEFAULT 100
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS materials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            title TEXT NOT NULL,
            file_path TEXT NOT NULL,
            uploaded_by TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tests (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            course_name TEXT NOT NULL,
            test_name TEXT NOT NULL,
            question_count INTEGER DEFAULT 10,
            test_link TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_email TEXT NOT NULL,
            subject TEXT NOT NULL,
            message TEXT NOT NULL,
            status TEXT DEFAULT 'Open',
            created_at TEXT
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS settings (
            key TEXT PRIMARY KEY,
            value TEXT
        )
    """)

    # Default maximum student limit
    cur.execute("INSERT OR IGNORE INTO settings (key, value) VALUES ('max_total_students', '100')")

    # Default demo accounts
    defaults = [
        ("Admin Lagviora", "admin@lagviora.com", "admin123", "Admin", "All", 1, "Paid"),
        ("Trainer Rahul", "trainer@lagviora.com", "trainer123", "Trainer", "Python & AI", 1, "Paid"),
        ("Student Aayansh", "student@lagviora.com", "student123", "Student", "Python & AI", 1, "Paid"),
    ]
    for u in defaults:
        cur.execute("""
            INSERT OR IGNORE INTO users (name, email, password, role, course, is_approved, fee_status)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, u)

    cur.execute("INSERT OR IGNORE INTO courses (course_name, duration, fee, max_students) VALUES ('Python & AI', '3 Months', 4999, 50)")
    cur.execute("INSERT OR IGNORE INTO courses (course_name, duration, fee, max_students) VALUES ('Web Development', '3 Months', 3999, 50)")
    cur.execute("INSERT OR IGNORE INTO courses (course_name, duration, fee, max_students) VALUES ('Data Analytics', '3 Months', 5999, 40)")

    cur.execute("SELECT COUNT(*) FROM batches")
    if cur.fetchone()[0] == 0:
        cur.executemany("""
            INSERT INTO batches (course_name, batch_name, start_date, timing, capacity, status)
            VALUES (?, ?, ?, ?, ?, ?)
        """, [
            ("Python & AI", "PY-A1", "2027-01-05", "7:00 PM", 30, "Upcoming"),
            ("Web Development", "WEB-B1", "2027-01-10", "6:00 PM", 30, "Upcoming"),
            ("Data Analytics", "DA-C1", "2027-01-15", "8:00 PM", 25, "Upcoming"),
        ])

    conn.commit()
    conn.close()

def get_setting(key, default=""):
    conn = get_conn()
    row = conn.execute("SELECT value FROM settings WHERE key=?", (key,)).fetchone()
    conn.close()
    return row[0] if row else default

def set_setting(key, value):
    conn = get_conn()
    conn.execute("INSERT OR REPLACE INTO settings (key, value) VALUES (?, ?)", (key, str(value)))
    conn.commit()
    conn.close()

def get_total_students_count():
    conn = get_conn()
    cnt = conn.execute("SELECT COUNT(*) FROM users WHERE role='Student'").fetchone()[0]
    conn.close()
    return cnt