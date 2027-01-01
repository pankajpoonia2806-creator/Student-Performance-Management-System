import sqlite3

DB_NAME = "student.db"


def get_connection():
    conn = sqlite3.connect(DB_NAME)
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS subjects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            subject_name TEXT NOT NULL,
            marks INTEGER NOT NULL CHECK(marks >= 0 AND marks <= 100),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            UNIQUE(user_id, subject_name COLLATE NOCASE)
        )
    """)

    conn.commit()
    conn.close()


def register_user(username, password):
    conn = get_connection()
    try:
        conn.execute(
            "INSERT INTO users (username, password) VALUES (?, ?)",
            (username, password)
        )
        conn.commit()
        return True
    except sqlite3.IntegrityError:
        return False
    finally:
        conn.close()


def login_user(username, password):
    conn = get_connection()
    try:
        cursor = conn.execute(
            "SELECT id FROM users WHERE username = ? AND password = ?",
            (username, password)
        )
        result = cursor.fetchone()
        return result[0] if result else None
    finally:
        conn.close()


def save_marks(user_id, subject_name, marks):
    conn = get_connection()
    try:
        conn.execute("""
            INSERT INTO subjects (user_id, subject_name, marks)
            VALUES (?, ?, ?)
            ON CONFLICT(user_id, subject_name)
            DO UPDATE SET marks = excluded.marks
        """, (user_id, subject_name, marks))
        conn.commit()
        return True
    finally:
        conn.close()


def get_marks(user_id):
    conn = get_connection()
    try:
        cursor = conn.execute("""
            SELECT subject_name, marks
            FROM subjects
            WHERE user_id = ?
            ORDER BY subject_name
        """, (user_id,))
        return cursor.fetchall()
    finally:
        conn.close()


def update_marks(user_id, subject_name, marks):
    conn = get_connection()
    try:
        cursor = conn.execute("""
            UPDATE subjects
            SET marks = ?
            WHERE user_id = ? AND subject_name = ?
        """, (marks, user_id, subject_name))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


def delete_subject(user_id, subject_name):
    conn = get_connection()
    try:
        cursor = conn.execute("""
            DELETE FROM subjects
            WHERE user_id = ? AND subject_name = ?
        """, (user_id, subject_name))
        conn.commit()
        return cursor.rowcount > 0
    finally:
        conn.close()


create_tables()
