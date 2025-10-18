#!/usr/bin/env python3
"""
Initialize SQLite database for stock discovery
Creates tables and indexes from schema.sql
"""

import sqlite3
import os
from pathlib import Path

# Database path
DB_PATH = Path(__file__).parent / "stocks.db"
SCHEMA_PATH = Path(__file__).parent / "schema.sql"

def init_database():
    """Initialize the database with schema"""
    print(f"Initializing database at: {DB_PATH}")

    # Read schema
    with open(SCHEMA_PATH, 'r') as f:
        schema_sql = f.read()

    # Create database and execute schema
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Execute schema (handles multiple statements)
    cursor.executescript(schema_sql)

    conn.commit()
    conn.close()

    print("✅ Database initialized successfully!")
    print(f"   Location: {DB_PATH}")
    print(f"   Size: {os.path.getsize(DB_PATH) / 1024:.2f} KB")

def check_database():
    """Check database tables and indexes"""
    conn = sqlite3.connect(DB_PATH)
    cursor = conn.cursor()

    # Get all tables
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
    tables = cursor.fetchall()

    print("\n📊 Database Tables:")
    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table[0]}")
        count = cursor.fetchone()[0]
        print(f"   - {table[0]}: {count} rows")

    # Get all indexes
    cursor.execute("SELECT name FROM sqlite_master WHERE type='index'")
    indexes = cursor.fetchall()

    print("\n🔍 Indexes:")
    for idx in indexes:
        print(f"   - {idx[0]}")

    conn.close()

if __name__ == "__main__":
    init_database()
    check_database()
