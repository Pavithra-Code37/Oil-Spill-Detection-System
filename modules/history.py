
import sqlite3
import os
from datetime import datetime

DB_PATH = "database/history.db"


def create_database():
    os.makedirs("database", exist_ok=True)

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS analysis_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                analysis_date TEXT,
                image_name TEXT,
                candidate_count INTEGER,
                image_width INTEGER,
                image_height INTEGER,
                status TEXT
            )
        """)
        connection.commit()
    finally:
        connection.close()


def save_analysis(
    image_name,
    candidate_count,
    image_width,
    image_height,
    status
):
    create_database()

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("""
            INSERT INTO analysis_history (
                analysis_date,
                image_name,
                candidate_count,
                image_width,
                image_height,
                status
            )
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            image_name,
            int(candidate_count),
            int(image_width),
            int(image_height),
            str(status)
        ))

        connection.commit()
    finally:
        connection.close()


def get_history():
    create_database()

    connection = sqlite3.connect(DB_PATH)

    try:
        cursor = connection.execute("""
            SELECT * FROM analysis_history
            ORDER BY id DESC
        """)

        return cursor.fetchall()
    finally:
        connection.close()


def clear_history():
    create_database()

    connection = sqlite3.connect(DB_PATH)

    try:
        connection.execute("DELETE FROM analysis_history")
        connection.commit()
    finally:
        connection.close()
