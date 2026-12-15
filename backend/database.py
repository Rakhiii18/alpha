import sqlite3
from pathlib import Path

DATABASE_PATH = Path(__file__).resolve().parent / "capturemoments.db"


def get_db_connection():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def create_tables():
    conn = get_db_connection()

    # Customer and photographer accounts
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL
        )
    """)

    # Add role to existing user databases
    user_columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(users)").fetchall()
    ]

    if "role" not in user_columns:
        conn.execute("""
            ALTER TABLE users
            ADD COLUMN role TEXT NOT NULL DEFAULT 'customer'
        """)

    # Photographer and studio information
    conn.execute("""
        CREATE TABLE IF NOT EXISTS photographers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE NOT NULL,
            account_type TEXT NOT NULL,
            studio_name TEXT,
            specialization TEXT NOT NULL,
            experience TEXT,
            bio TEXT,
            portfolio_url TEXT,
            approval_status TEXT DEFAULT 'Pending',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Customer bookings
    conn.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            service TEXT NOT NULL,
            booking_date TEXT NOT NULL,
            booking_time TEXT NOT NULL,
            customer_name TEXT NOT NULL,
            customer_email TEXT NOT NULL,
            status TEXT DEFAULT 'Pending',
            FOREIGN KEY (user_id) REFERENCES users(id)
        )
    """)

    # Add photographer assignment to existing bookings
    booking_columns = [
        row["name"]
        for row in conn.execute("PRAGMA table_info(bookings)").fetchall()
    ]

    if "photographer_id" not in booking_columns:
        conn.execute("""
            ALTER TABLE bookings
            ADD COLUMN photographer_id INTEGER
        """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_bookings_user
        ON bookings(user_id)
    """)

    conn.execute("""
        CREATE INDEX IF NOT EXISTS idx_bookings_photographer
        ON bookings(photographer_id)
    """)

    conn.commit()
    conn.close()


if __name__ == "__main__":
    create_tables()
    print("Database updated successfully!")