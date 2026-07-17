import sqlite3
from datetime import datetime

def initialize_database():
    conn = sqlite3.connect('secret_investigation.db')
    cursor = conn.cursor()
    cursor.execute("PRAGMA foreign_keys = ON;")

    # 1. Entities Table (Targets)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS entities (
        entity_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        type TEXT NOT NULL,
        alias TEXT,
        notes TEXT,
        created_at TEXT NOT NULL
    )
    ''')

    # 2. Attributes Table (Phone numbers, IPs, Plates)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS attributes (
        attribute_id INTEGER PRIMARY KEY AUTOINCREMENT,
        entity_id INTEGER,
        type TEXT NOT NULL,
        value TEXT NOT NULL,
        verification_status TEXT DEFAULT 'Unverified',
        FOREIGN KEY (entity_id) REFERENCES entities(entity_id) ON DELETE CASCADE
    )
    ''')

    # 3. Timeline Events Table
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS events (
        event_id INTEGER PRIMARY KEY AUTOINCREMENT,
        title TEXT NOT NULL,
        description TEXT,
        event_date TEXT NOT NULL,
        source_evidence TEXT,
        created_at TEXT NOT NULL
    )
    ''')

    # 4. Relationships Table (The Links)
    cursor.execute('''
    CREATE TABLE IF NOT EXISTS relationships (
        relationship_id INTEGER PRIMARY KEY AUTOINCREMENT,
        source_entity_id INTEGER,
        target_entity_id INTEGER,
        connection_type TEXT NOT NULL,
        confidence_level TEXT,
        FOREIGN KEY (source_entity_id) REFERENCES entities(entity_id) ON DELETE CASCADE,
        FOREIGN KEY (target_entity_id) REFERENCES entities(entity_id) ON DELETE CASCADE
    )
    ''')

    conn.commit()
    conn.close()
    print("[+] Secret Investigation Database built successfully!")

if __name__ == "__main__":
    initialize_database()
