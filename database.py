import sqlite3
import json
import os
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "resume_screener.db")


def init_db():
    conn = sqlite3.connect(DB_PATH)
    conn.cursor().execute("""
        CREATE TABLE IF NOT EXISTS screenings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            job_description TEXT,
            results TEXT,
            timestamp TEXT,
            total_resumes INTEGER
        )
    """)
    conn.commit()
    conn.close()


def save_screening(job_description: str, results: list):
    conn = sqlite3.connect(DB_PATH)
    conn.cursor().execute(
        "INSERT INTO screenings (job_description, results, timestamp, total_resumes) VALUES (?,?,?,?)",
        (job_description[:500], json.dumps(results), datetime.now().strftime("%Y-%m-%d %H:%M:%S"), len(results)),
    )
    conn.commit()
    conn.close()


def get_history():
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()
    cursor.execute("SELECT id, job_description, results, timestamp, total_resumes FROM screenings ORDER BY id DESC LIMIT 20")
    rows = cursor.fetchall()
    conn.close()
    return [{"id": r[0], "job_description": r[1], "results": json.loads(r[2]), "timestamp": r[3], "total_resumes": r[4]} for r in rows]


def clear_history():
    conn = sqlite3.connect(DB_PATH)
    conn.cursor().execute("DELETE FROM screenings")
    conn.commit()
    conn.close()
