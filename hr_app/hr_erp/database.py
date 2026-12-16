"""Kết nối SQLite + tạo bảng."""
import sqlite3

from config import DB_FILE


class Database:
    def __init__(self, path=DB_FILE):
        self.conn = sqlite3.connect(path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.create_tables()

    def create_tables(self):
        self.conn.executescript("""
        CREATE TABLE IF NOT EXISTS departments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE,
            description TEXT
        );
        CREATE TABLE IF NOT EXISTS employees (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            code TEXT NOT NULL UNIQUE,
            full_name TEXT NOT NULL,
            gender TEXT,
            dob TEXT,
            phone TEXT,
            email TEXT,
            department_id INTEGER REFERENCES departments(id) ON DELETE SET NULL,
            position TEXT,
            base_salary REAL DEFAULT 0,
            start_date TEXT,
            status TEXT DEFAULT 'Đang làm'
        );
        CREATE TABLE IF NOT EXISTS attendance (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
            work_date TEXT NOT NULL,
            check_in TEXT,
            check_out TEXT
        );
        CREATE TABLE IF NOT EXISTS leaves (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            employee_id INTEGER NOT NULL REFERENCES employees(id) ON DELETE CASCADE,
            from_date TEXT NOT NULL,
            to_date TEXT NOT NULL,
            reason TEXT,
            status TEXT DEFAULT 'Chờ duyệt'
        );
        """)
        if not self.query("SELECT 1 FROM departments LIMIT 1"):
            for name in ("Ban giám đốc", "Nhân sự", "Kế toán", "Kinh doanh", "Kỹ thuật"):
                self.conn.execute("INSERT INTO departments(name) VALUES (?)", (name,))
        self.conn.commit()

    def query(self, sql, params=()):
        return self.conn.execute(sql, params).fetchall()

    def execute(self, sql, params=()):
        cur = self.conn.execute(sql, params)
        self.conn.commit()
        return cur
