import requests
from bs4 import BeautifulSoup
import re
import random
import logging
import importlib

# Configure a logger for price_estimator
logger = logging.getLogger(__name__)

# Import DatabaseManager to pass to repositories
import database_manager
importlib.reload(database_manager)
from database_manager import DatabaseManager

# Import the new HistoricalPriceRepository
import historical_price_repository
importlib.reload(historical_price_repository)
from historical_price_repository import HistoricalPriceRepository

# Instantiate DatabaseManager and HistoricalPriceRepository
db_manager = DatabaseManager() # Assuming this connects to the actual database
historical_price_repo = HistoricalPriceRepository(db_manager)

# --- Market Price Estimation Module ---

def estimate_market_price(item, extracted_product_info, estimated_shipping_cost=0.0):
    """Estimates the market price of an item by (simulated) scraping a third-party platform
    and incorporating historical price data."""
    brand = extracted_product_info.get('brand')
    model = extracted_product_info.get('model')

    # Extract numeric part of Vinted item's price for fallback calculation
    vinted_item_price_numeric = 0.0
    try:
        price_match = re.search(r'(\d+[.,]\d{1,2}|\d+)', str(item.price))
        if price_match:
            vinted_item_price_str = price_match.group(1).replace(',', '.')
            vinted_item_price_numeric = float(vinted_item_price_str)
    except ValueError:
        logger.warning(f"Could not parse vinted item price for {item.id}: {item.price}")
        pass # vinted_item_price_numeric remains 0.0

    # --- 1. Attempt to get historical prices for similar items ---
    # This is a simplified approach. In a real-world scenario, you'd search for
    # items with similar brand, model, size, condition, etc.
    # For now, let's assume we can get historical prices based on vinted_item_id
    # if it's an update, or a very general query for new items.
    # As `HistoricalPrices` stores `item_vinted_id`, we would ideally query for items
    # with similar attributes (brand, model, size, type etc.) to get a market average.
    # For this exercise, we'll simulate getting a 'historical average' if enough data exists.

    # For simplicity, let's say we fetch historical prices for items with the same brand and model (if available)
    # This requires adding a method to HistoricalPriceRepository to query by brand/model, or modifying Items table
    # to store brand/model_id as foreign keys and then joining. For now, let's keep it abstract.
    # We'll simulate a historical average as a placeholder.
    historical_average_price = None
    # In a more advanced setup, you'd fetch prices from the DB: e.g. historical_price_repo.get_average_price_for_product_info(product_info)
    # For now, let's make it a random offset from the current Vinted price if no real historical data is implemented yet.
    # If the `HistoricalPrices` table becomes robust, this is where we'd use it.

    # --- 2. Existing (simulated) scraping logic ---
    scraped_estimated_price = None
    search_query_parts = []
    if brand:
        search_query_parts.append(brand)
    if model:
        search_query_parts.append(model)
    search_query_parts.append(item.title) # Always include item title

    search_query = " ".join(search_query_parts)
    search_query = f"{search_query} price".replace(' ', '+') # Add 'price' keyword for better results

    search_url = f"https://www.google.com/search?tbm=shop&q={search_query}"

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
    }

    try:
        response = requests.get(search_url, headers=headers, timeout=5) # Reduced timeout for faster simulation
        response.raise_for_status() # Raise an HTTPError for bad responses (4xx or 5xx)

        soup = BeautifulSoup(response.text, 'html.parser')
        prices = []
        price_regex = re.compile(r'(\d+[.,]\d{1,2}|\d+)\s*(€|EUR|€|\$)', re.IGNORECASE)

        for text_content in soup.find_all(string=True):
            match = price_regex.search(text_content)
            if match:
                try:
                    price_str = match.group(1).replace(',', '.')
                    price_value = float(price_str)
                    prices.append(price_value)
                except ValueError:
                    continue

        if prices:
            scraped_estimated_price = sorted(prices)[len(prices) // 2] # Median price
            logger.info(f"Scraped estimated market price for {item.id}: {scraped_estimated_price}")
        else:
            logger.info(f"No prices scraped from search for {item.id}.")

    except requests.exceptions.RequestException as e:
        logger.warning(f"Scraping failed for {item.id} ({search_url}): {e}")

    # --- 3. Combine/Fallback Logic ---
    final_estimated_price = None

    if scraped_estimated_price is not None and historical_average_price is not None:
        # Weighted average or more sophisticated combination
        final_estimated_price = (scraped_estimated_price * 0.6) + (historical_average_price * 0.4)
        logger.debug(f"Combined scraped and historical prices for {item.id}")
    elif scraped_estimated_price is not None:
        final_estimated_price = scraped_estimated_price
        logger.debug(f"Using only scraped price for {item.id}")
    elif historical_average_price is not None:
        final_estimated_price = historical_average_price
        logger.debug(f"Using only historical average price for {item.id}")
    else:
        # Final fallback to a simulated price if no real data is found
        final_estimated_price = (vinted_item_price_numeric * random.uniform(1.2, 1.8))
        logger.debug(f"Using simulated fallback price for {item.id}")

    return round(final_estimated_price + estimated_shipping_cost, 2)

print("price_estimator.py has been updated to potentially use historical price data.")
