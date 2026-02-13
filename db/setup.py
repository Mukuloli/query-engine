"""
Set up the PostgreSQL database: create tables and insert seed data.
Uses psycopg2 so you don't need psql in PATH.

Usage: python db/setup.py
"""
import os
import sys
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")


def run_sql_file(conn, filepath):
    """Read and execute a .sql file."""
    with open(filepath, "r", encoding="utf-8") as f:
        sql = f.read()
    cur = conn.cursor()
    cur.execute(sql)
    conn.commit()
    cur.close()
    print(f"  Executed: {filepath}")


if __name__ == "__main__":
    print("Database Setup")
    print("=" * 40)

    try:
        conn = psycopg2.connect(DATABASE_URL)
        print(f"Connected to database.")
    except Exception as e:
        print(f"ERROR: Could not connect to database: {e}")
        sys.exit(1)

    # Run schema
    print("\n1. Creating tables...")
    run_sql_file(conn, os.path.join("db", "schema.sql"))

    # Run seed data
    print("\n2. Inserting seed data...")
    run_sql_file(conn, os.path.join("db", "seed.sql"))

    conn.close()
    print("\nDone! Database is ready.")
