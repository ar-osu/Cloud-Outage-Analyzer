import sqlite3
from pathlib import Path

DB_PATH = Path("data/outages.db")

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DB_PATH)
    conn.execute("PRAGMA foreign_keys = ON;")
    return conn

def init_db():
    conn = get_connection()
    cursor = conn.cursor()

    cursor.executescript("""
    CREATE TABLE IF NOT EXISTS incidents (
        incident_id TEXT PRIMARY KEY,
        provider TEXT NOT NULL,
        name TEXT NOT NULL,
        impact TEXT,
        status TEXT,
        created_at TEXT,
        updated_at TEXT,
        resolved_at TEXT
    );

    CREATE TABLE IF NOT EXISTS incident_updates (
        update_id TEXT PRIMARY KEY,
        incident_id TEXT NOT NULL,
        status TEXT,
        created_at TEXT,
        body TEXT,
        FOREIGN KEY (incident_id) REFERENCES incidents(incident_id) ON DELETE CASCADE
    );

    CREATE TABLE IF NOT EXISTS incident_components (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        incident_id TEXT NOT NULL,
        component_id TEXT,
        component_name TEXT,
        status TEXT,
        UNIQUE(incident_id, component_id),
        FOREIGN KEY (incident_id) REFERENCES incidents(incident_id) ON DELETE CASCADE
    );
    """)

    conn.commit()
    conn.close()
    print(f"[DB] Database initialized at {DB_PATH}")

if __name__ == "__main__":
    init_db()
