import sqlite3
from database_manager import DatabaseManager

class HistoricalPriceRepository:
    def __init__(self, db_manager: DatabaseManager):
        self.db_manager = db_manager

    def add_historical_price(self, item_vinted_id: str, recorded_price: float) -> int:
        conn = self.db_manager._connect()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO HistoricalPrices (item_vinted_id, recorded_price) VALUES (?, ?)", (item_vinted_id, recorded_price))
            conn.commit()
            return cursor.lastrowid
        finally:
            conn.close()

print("historical_price_repository.py created.")
