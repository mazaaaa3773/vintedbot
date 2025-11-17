import sqlite3
from database_manager import DatabaseManager

class ItemRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def add_item(self, vinted_item_id: str, title: str, description: str, price: float, currency: str, url: str, photo_url: str = None, condition: str = None, brand: str = None, model: str = None, size: str = None, color: str = None, material: str = None, style: str = None, is_good_deal: bool = False) -> int:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        try:
            cursor.execute("""
                INSERT INTO Items (vinted_item_id, title, description, price, currency, url, photo_url, condition, brand, model, size, color, material, style, is_good_deal)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (vinted_item_id, title, description, price, currency, url, photo_url, condition, brand, model, size, color, material, style, is_good_deal))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            existing_item = self.get_item_by_vinted_item_id(vinted_item_id)
            return existing_item[0] if existing_item else None
        finally:
            conn.close()

    def get_item_by_vinted_item_id(self, vinted_item_id: str) -> tuple:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        cursor.execute("SELECT item_id, vinted_item_id, title, description, price, currency, url, photo_url, condition, brand, model, size, color, material, style, is_good_deal, alert_sent_at, found_at FROM Items WHERE vinted_item_id = ?", (vinted_item_id,))
        item = cursor.fetchone()
        conn.close()
        return item

    def update_item_alert_status(self, vinted_item_id: str, alert_sent_at: str):
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        cursor.execute("UPDATE Items SET alert_sent_at = ? WHERE vinted_item_id = ?", (alert_sent_at, vinted_item_id))
        conn.commit()
        conn.close()

print("item_repository.py created.")
