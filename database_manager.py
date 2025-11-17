import sqlite3
import os

PROJECT_ROOT = "vinted_bot"
DATABASE_NAME = "vinted_data.db"
DATABASE_PATH = os.path.join(PROJECT_ROOT, DATABASE_NAME)

class DatabaseManager:
    def __init__(self, db_path=DATABASE_PATH):
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)

    def _connect(self):
        return sqlite3.connect(self.db_path)

    def initialize_db(self):
        """Initializes the SQLite database, creating tables if they don't exist."""
        conn = self._connect()
        cursor = conn.cursor()

        # Users table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Users (
                user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                telegram_chat_id TEXT UNIQUE NOT NULL,
                username TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # SearchConfigurations table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS SearchConfigurations (
                config_id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                search_url TEXT NOT NULL,
                is_active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES Users(user_id)
            );
        """)

        # Items table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS Items (
                item_id INTEGER PRIMARY KEY AUTOINCREMENT,
                vinted_item_id TEXT UNIQUE NOT NULL,
                title TEXT NOT NULL,
                description TEXT,
                price REAL NOT NULL,
                currency TEXT NOT NULL,
                url TEXT UNIQUE NOT NULL,
                photo_url TEXT,
                condition TEXT,
                brand TEXT,
                model TEXT,
                size TEXT,
                color TEXT,
                material TEXT,
                style TEXT,
                is_good_deal BOOLEAN DEFAULT 0,
                alert_sent_at TIMESTAMP,
                found_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            );
        """)

        # ProductAttributes table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ProductAttributes (
                attribute_id INTEGER PRIMARY KEY AUTOINCREMENT,
                type TEXT NOT NULL, -- e.g., 'brand', 'model_keyword', 'color', 'material', 'style'
                value TEXT UNIQUE NOT NULL
            );
        """)

        # HistoricalPrices table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS HistoricalPrices (
                price_id INTEGER PRIMARY KEY AUTOINCREMENT,
                item_vinted_id TEXT NOT NULL,
                recorded_price REAL NOT NULL,
                recorded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (item_vinted_id) REFERENCES Items(vinted_item_id)
            );
        """)

        conn.commit()
        conn.close()
        print(f"Database initialized at {self.db_path}")
