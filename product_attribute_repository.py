import sqlite3
from database_manager import DatabaseManager

class ProductAttributeRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def add_product_attribute(self, type: str, value: str) -> int:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO ProductAttributes (type, value) VALUES (?, ?)", (type, value))
            conn.commit()
            return cursor.lastrowid
        except sqlite3.IntegrityError:
            return None # Attribute already exists
        finally:
            conn.close()

    def get_product_attributes_by_type(self, type: str) -> list[str]:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        cursor.execute("SELECT value FROM ProductAttributes WHERE type = ?", (type,))
        attributes = [row[0] for row in cursor.fetchall()]
        conn.close()
        return attributes

print("product_attribute_repository.py created.")
