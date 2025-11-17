import re
import random

# Import external modules
from product_analyzer import extract_and_normalize_product_info
from price_estimator import estimate_market_price
from deal_detector import is_good_deal

# Import repository classes for database interaction
from item_repository import ItemRepository
from product_attribute_repository import ProductAttributeRepository # May not be directly used here, but for context
from historical_price_repository import HistoricalPriceRepository

class DealService:
    def __init__(self, item_repo: ItemRepository, historical_price_repo: HistoricalPriceRepository):
        self.item_repo = item_repo
        self.historical_price_repo = historical_price_repo

    def process_new_item(self, item) -> dict:
        """Processes a new Vinted item to detect if it's a good deal and stores it.

        Args:
            item: A Vinted item object (from pyVinted).

        Returns:
            A dictionary containing item processing results, including the deal status.
        """
        item_id_str = str(item.id)

        # Parse numeric price
        vinted_item_price_numeric = 0.0
        try:
            price_match = re.search(r"(\d+[.,]\d{1,2}|\d+)", str(item.price))
            if price_match:
                vinted_item_price_str = price_match.group(1).replace(",", ".")
                vinted_item_price_numeric = float(vinted_item_price_str)
        except ValueError:
            pass # vinted_item_price_numeric remains 0.0

        # Rough costs (can be made dynamic/learned later)
        estimated_shipping_cost = random.uniform(3.0, 7.0)
        vinted_shipping_cost = random.uniform(3.0, 7.0)
        vinted_buyer_protection_fee = vinted_item_price_numeric * random.uniform(0.03, 0.05)

        # 1. Analyze product info
        product_info = extract_and_normalize_product_info(item)

        # 2. Estimate market price
        estimated_market_price = estimate_market_price(item, product_info, estimated_shipping_cost)

        # 3. Detect if it's a good deal
        is_deal = is_good_deal(
            item,
            estimated_market_price,
            product_info,
            vinted_shipping_cost,
            vinted_buyer_protection_fee,
            size=product_info.get("size"),
            color=product_info.get("color"),
            material=product_info.get("material"),
            style=product_info.get("style"),
        )

        # 4. Add item to database (ItemRepository)
        self.item_repo.add_item(
            vinted_item_id=item_id_str,
            title=item.title,
            description=getattr(item, 'description', ''),
            price=vinted_item_price_numeric,
            currency=item.currency,
            url=item.url,
            photo_url=getattr(item, 'photo', None),
            condition=getattr(item, 'status', 'unknown'),
            brand=product_info.get('brand'),
            model=product_info.get('model'),
            size=product_info.get('size'),
            color=product_info.get('color'),
            material=product_info.get('material'),
            style=product_info.get('style'),
            is_good_deal=is_deal
        )

        # 5. Add to historical prices (HistoricalPriceRepository)
        self.historical_price_repo.add_historical_price(item_id_str, vinted_item_price_numeric)

        return {
            "item_id": item_id_str,
            "title": item.title,
            "vinted_price": vinted_item_price_numeric,
            "estimated_market_price": estimated_market_price,
            "is_good_deal": is_deal,
            "url": item.url,
            "photo_url": getattr(item, 'photo', None)
        }

print("deal_service.py created with DealService class.")
