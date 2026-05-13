"""
Veritabanı bağlantı katmanı.
SQLite veritabanı bağlantısını yönetir ve tabloları oluşturur.
"""

import sqlite3
import logging
import os

logger = logging.getLogger(__name__)

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "afethazir.db")


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    logger.info("Veritabanı başlatılıyor: %s", DB_PATH)
    conn = get_connection()
    try:
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS family_profiles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                age INTEGER NOT NULL,
                category TEXT NOT NULL,
                health_conditions TEXT DEFAULT '[]',
                special_needs TEXT DEFAULT '',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS emergency_contacts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                relationship TEXT,
                priority INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS bag_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_name TEXT NOT NULL,
                category TEXT NOT NULL,
                quantity REAL DEFAULT 0,
                unit TEXT DEFAULT 'adet',
                expiry_date TEXT,
                last_checked TEXT,
                is_available INTEGER DEFAULT 0
            );

            CREATE TABLE IF NOT EXISTS emergency_plans (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                plan_type TEXT,
                content TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                updated_at TEXT DEFAULT CURRENT_TIMESTAMP
            );

            CREATE TABLE IF NOT EXISTS interaction_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_message TEXT,
                agent_response TEXT,
                tools_used TEXT DEFAULT '[]',
                intent TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            );
        """)
        conn.commit()
        logger.info("Veritabanı tabloları oluşturuldu.")
    finally:
        conn.close()
