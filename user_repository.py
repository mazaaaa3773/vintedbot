import sqlite3
from database_manager import DatabaseManager # Import the DatabaseManager for connection

class UserRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def add_user(self, telegram_chat_id: str, username: str = None) -> int:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO Users (telegram_chat_id, username) VALUES (?, ?)", (telegram_chat_id, username))
            conn.commit()
            # print(f"User {username} ({telegram_chat_id}) added.") # Suppress for cleaner output
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            # print(f"User with chat_id {telegram_chat_id} already exists.") # Suppress for cleaner output
            existing_user = self.get_user_by_chat_id(telegram_chat_id)
            return existing_user[0] if existing_user else None
        finally:
            conn.close()

    def get_user_by_chat_id(self, telegram_chat_id: str) -> tuple:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        cursor.execute("SELECT user_id, telegram_chat_id, username, created_at FROM Users WHERE telegram_chat_id = ?", (telegram_chat_id,))
        user = cursor.fetchone()
        conn.close()
        return user

print("user_repository.py created.")
