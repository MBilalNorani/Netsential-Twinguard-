
# NetSentinel TwinGuard - Database Setup

import sqlite3
from pathlib import Path

# Find the database folder
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "netsential.db"


# Connect to the SQLite database
def get_connection():

    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row

    return connection


# Create the required database tables
def initialize_database():

    with get_connection() as connection:

        # User accounts, email verification and password reset information
        connection.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL UNIQUE,
                email TEXT NOT NULL UNIQUE,
                password_hash TEXT NOT NULL,

                is_verified INTEGER DEFAULT 0,

                otp_hash TEXT,
                otp_expiry TEXT,

                reset_otp_hash TEXT,
                reset_otp_expiry TEXT,

                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Security activity records
        connection.execute("""
            CREATE TABLE IF NOT EXISTS security_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                event_type TEXT NOT NULL,
                description TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Check which columns already exist in an older database
        existing_columns = [
            row["name"]
            for row in connection.execute(
                "PRAGMA table_info(users)"
            ).fetchall()
        ]

        # Add email verification columns if missing
        if "is_verified" not in existing_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN is_verified INTEGER DEFAULT 0"
            )

        if "otp_hash" not in existing_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN otp_hash TEXT"
            )

        if "otp_expiry" not in existing_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN otp_expiry TEXT"
            )

        # Add password reset columns if missing
        if "reset_otp_hash" not in existing_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN reset_otp_hash TEXT"
            )

        if "reset_otp_expiry" not in existing_columns:
            connection.execute(
                "ALTER TABLE users ADD COLUMN reset_otp_expiry TEXT"
            )

        connection.commit()


# Initialize database when this file runs directly
if __name__ == "__main__":

    initialize_database()

    print("NetSentinel database initialized successfully!")
    print(f"Database location: {DB_PATH}")
