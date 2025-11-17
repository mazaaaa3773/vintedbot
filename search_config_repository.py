import sqlite3
from database_manager import DatabaseManager

class SearchConfigRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def add_search_configuration(self, user_id: int, search_url: str, is_active: bool = True) -> int:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO SearchConfigurations (user_id, search_url, is_active) VALUES (?, ?, ?)", (user_id, search_url, is_active))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

    def get_search_configurations_for_user(self, user_id: int) -> list[tuple]:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        cursor.execute("SELECT config_id, user_id, search_url, is_active, created_at FROM SearchConfigurations WHERE user_id = ? AND is_active = 1", (user_id,))
        configs = cursor.fetchall()
        conn.close()
        return configs

    def get_all_active_search_configurations(self) -> list[tuple]:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        cursor.execute("SELECT config_id, user_id, search_url, is_active, created_at FROM SearchConfigurations WHERE is_active = 1")
        configs = cursor.fetchall()
        conn.close()
        return configs

print("search_config_repository.py created.")
