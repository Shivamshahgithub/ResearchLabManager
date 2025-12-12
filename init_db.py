# init_db.py
import sqlite3
import os

DB_NAME = "research_lab.db"

def init_db():
    # delete old db if it exists, to start fresh
    if os.path.exists(DB_NAME):
        os.remove(DB_NAME)

    conn = sqlite3.connect(DB_NAME)
    # enable foreign keys
    conn.execute("PRAGMA foreign_keys = ON;")

    with open("schema.sql", "r") as f:
        conn.executescript(f.read())

    with open("insert_data.sql", "r") as f:
        conn.executescript(f.read())

    conn.commit()
    conn.close()
    print("Database created and populated successfully.")

if __name__ == "__main__":
    init_db()
