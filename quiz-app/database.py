import sqlite3
import os

# database path configuration
DB_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quiz.db")

def get_connection():
    return sqlite3.connect(DB_PATH)

def create_tables():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS questions (
            id INTEGER PRIMARY KEY,
            topic TEXT,
            question TEXT,
            answer TEXT,
            difficulty INTEGER
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS results (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            question_id INTEGER,
            correct INTEGER,
            skill_level INTEGER,
            timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY(user_id) REFERENCES users(id),
            FOREIGN KEY(question_id) REFERENCES questions(id)
        )
    """)

    conn.commit()
    conn.close()

def insert_questions_from_json(json_data):
    conn = get_connection()
    cur = conn.cursor()
    for q in json_data:
        cur.execute("""
            INSERT OR IGNORE INTO questions (id, topic, question, answer, difficulty)
            VALUES (?, ?, ?, ?, ?)
        """, (q["id"], q["topic"], q["question"], q["answer"], q["difficulty"]))
    conn.commit()
    conn.close()
