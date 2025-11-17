import asyncio
import time
import re
import random
import logging
from datetime import datetime
import importlib

from telegram.ext import Application
from telegram.error import TelegramError

# --- Import custom JSON formatter ---
import json_formatter
importlib.reload(json_formatter)
from json_formatter import JsonFormatter

# --- Import modules and reload them to ensure latest versions are used ---
import config_manager
importlib.reload(config_manager)
from config_manager import ConfigService, PROJECT_ROOT

import database_manager
importlib.reload(database_manager)
from database_manager import DatabaseManager

import user_repository
importlib.reload(user_repository)
from user_repository import UserRepository

import search_config_repository
importlib.reload(search_config_repository)
from search_config_repository import SearchConfigRepository

import item_repository
importlib.reload(item_repository)
from item_repository import ItemRepository

import product_attribute_repository
importlib.reload(product_attribute_repository)
from product_attribute_repository import ProductAttributeRepository

import historical_price_repository
importlib.reload(historical_price_repository)
from historical_price_repository import HistoricalPriceRepository

import vinted_client
importlib.reload(vinted_client) # Reload vinted_client to get retry logic
from vinted_client import VintedClient, VintedAPIError # Import VintedAPIError

import product_analyzer # Needs to be reloaded as it was modified
importlib.reload(product_analyzer)

import price_estimator # Needs to be reloaded as it was modified
importlib.reload(price_estimator)

import deal_detector # Needs to be reloaded as it was modified
importlib.reload(deal_detector)

import telegram_alerter # Needs to be reloaded as it was modified
importlib.reload(telegram_alerter)
from telegram_alerter import send_telegram_alert

import deal_service # Import the new DealService
importlib.reload(deal_service)
from deal_service import DealService



# Instantiate ConfigService and DatabaseManager
config_service = ConfigService()
db_manager = DatabaseManager()

# Instantiate all repositories
user_repo = UserRepository(db_manager)
search_config_repo = SearchConfigRepository(db_manager)
item_repo = ItemRepository(db_manager)
product_attribute_repo = ProductAttributeRepository(db_manager) # Used by product_analyzer directly, but good to have here for completeness/future
historical_price_repo = HistoricalPriceRepository(db_manager)

# Instantiate DealService
deal_service = DealService(item_repo=item_repo, historical_price_repo=historical_price_repo)

# Configure logging with JSON formatter
root_logger = logging.getLogger()
root_logger.setLevel(logging.INFO)

# Remove existing handlers to prevent duplicate logs
if root_logger.hasHandlers():
    root_logger.handlers.clear()

# Create a StreamHandler for console output
stream_handler = logging.StreamHandler()

# Create an instance of the JsonFormatter and set it for the handler
json_formatter_instance = JsonFormatter()
stream_handler.setFormatter(json_formatter_instance)

# Add the handler to the root logger
root_logger.addHandler(stream_handler)


# Initialize Telegram Application
application = None
if config_service.telegram_bot_token and config_service.telegram_bot_token != "VOTRE_TOKEN_TELEGRAM":
    try:
        application = Application.builder().token(config_service.telegram_bot_token).build()
        logging.info("Telegram Application object initialized in main_bot.py.", extra={'event': 'telegram_init', 'status': 'success'})
    except Exception as e:
        logging.error(f"Error initializing Telegram Application in main_bot.py: {e}", exc_info=True, extra={'event': 'telegram_init', 'status': 'failure', 'error_message': str(e)})
else:
    logging.warning("Telegram bot token not configured. Telegram functionality will be limited.", extra={'event': 'telegram_init', 'status': 'warning'})


async def run_bot():
    """Main loop of the Vinted Deal Finder Bot."""
    logging.info("Starting Vinted Deal Finder Bot", extra={'event': 'bot_start', 'delay_seconds': config_service.loop_delay_seconds})

    if not application:
        logging.error("Telegram Application is not initialized. Bot cannot run.", extra={'event': 'bot_run', 'status': 'failure', 'reason': 'telegram_not_initialized'})
        return

    telegram_chat_id = config_service.telegram_chat_id
    if telegram_chat_id in ["VOTRE_CHAT_ID_TELEGRAM", None] or config_service.telegram_bot_token in ["VOTRE_TOKEN_TELEGRAM", None]:
        logging.warning("Telegram bot token or chat ID not properly configured. Alerts will NOT be sent.", extra={'event': 'telegram_config', 'status': 'warning'})
        send_alerts = False
    else:
        send_alerts = True
        logging.info("Telegram configured for sending alerts.", extra={'event': 'telegram_config', 'status': 'success'})

    try:
        await application.initialize()
        await application.start()
        logging.info("Telegram Application started successfully.", extra={'event': 'telegram_app_start', 'status': 'success'})

        while True:
            logging.info(f"New Bot Cycle Started at {time.ctime()}", extra={'event': 'bot_cycle_start', 'timestamp': time.time()})

            # Retrieve active search configurations from the database
            search_configurations_db = search_config_repo.get_all_active_search_configurations()
            if not search_configurations_db:
                logging.warning("No active search configurations found in the database. Waiting for next cycle.", extra={'event': 'no_search_configs', 'status': 'warning'})
                await asyncio.sleep(config_service.loop_delay_seconds)
                continue

            # Use the search_url from the DB for each configuration
            for config_data in search_configurations_db:
                config_id, user_id, search_url, is_active, _ = config_data # Unpack all elements, including created_at
                logging.info(f"Searching configuration (ID: {config_id}) for user (ID: {user_id}): {search_url}", extra={'event': 'search_config', 'config_id': config_id, 'user_id': user_id, 'search_url': search_url})

                try:
                    items = config_service.vinted_client.search(search_url)
                    logging.info(f"Found {len(items)} items.", extra={'event': 'items_found', 'count': len(items), 'search_url': search_url})

                    for item in items:
                        # Check if item has already been processed using its vinted_item_id
                        existing_item = item_repo.get_item_by_vinted_item_id(str(item.id))
                        if existing_item:
                            logging.debug(f"Item {item.id} already processed. Skipping.", extra={'event': 'item_skip', 'vinted_item_id': str(item.id), 'reason': 'already_processed'})
                            continue

                        logging.info(f"Processing new item: ID={item.id}, Title='{item.title}', Price={item.price} {item.currency}", extra={'event': 'item_processing', 'vinted_item_id': str(item.id), 'title': item.title, 'price': item.price})

                        try:
                            # Use DealService to process the item
                            processed_item_data = deal_service.process_new_item(item)

                            logging.info(f"   Vinted Price: {processed_item_data['vinted_price']}, Estimated Market Price: {processed_item_data['estimated_market_price']}", extra={'event': 'price_comparison', 'vinted_item_id': processed_item_data['item_id'], 'vinted_price': processed_item_data['vinted_price'], 'estimated_market_price': processed_item_data['estimated_market_price']})
                            logging.info(f"   Is Good Deal: {processed_item_data['is_good_deal']}", extra={'event': 'deal_detection', 'vinted_item_id': processed_item_data['item_id'], 'is_good_deal': processed_item_data['is_good_deal']})

                            if processed_item_data['is_good_deal'] and send_alerts:
                                logging.info(f"Good deal detected! Sending Telegram alert for {processed_item_data['item_id']}...", extra={'event': 'telegram_alert_send', 'vinted_item_id': processed_item_data['item_id'], 'deal_status': 'good_deal'})
                                try:
                                    await send_telegram_alert(application, telegram_chat_id, item, processed_item_data['estimated_market_price'], processed_item_data['is_good_deal'])
                                    item_repo.update_item_alert_status(processed_item_data['item_id'], datetime.now().isoformat()) # Record alert sent time
                                except TelegramError as e:
                                    logging.error(f"Failed to send Telegram alert after retries for item {processed_item_data['item_id']}: {e}", exc_info=True, extra={'event': 'telegram_alert_failed_retries', 'vinted_item_id': processed_item_data['item_id'], 'error_message': str(e)})
                            elif not send_alerts:
                                logging.warning("Alert not sent: Telegram not configured.", extra={'event': 'telegram_alert_skip', 'vinted_item_id': processed_item_data['item_id'], 'reason': 'telegram_not_configured'})

                        except Exception as item_e:
                            logging.error(f"Error processing item ID {item.id}: {str(item_e)}", exc_info=True, extra={'event': 'item_processing_error', 'vinted_item_id': str(item.id), 'error_message': str(item_e)})

                except VintedAPIError as e: # Catch custom VintedAPIError
                    logging.error(f"Vinted API error fetching configuration (ID: {config_id}) from {search_url} after retries: {e}", exc_info=True, extra={'event': 'fetch_config_vinted_error_retries', 'config_id': config_id, 'search_url': search_url, 'error_message': str(e)})
                except Exception as e:
                    logging.error(f"Error fetching configuration (ID: {config_id}) from {search_url}: {e}", exc_info=True, extra={'event': 'fetch_config_error', 'config_id': config_id, 'search_url': search_url, 'error_message': str(e)})

            logging.info("Cycle finished.", extra={'event': 'bot_cycle_end'})

            logging.info(f"Waiting {config_service.loop_delay_seconds} seconds before next cycle...", extra={'event': 'bot_sleep', 'duration_seconds': config_service.loop_delay_seconds})
            await asyncio.sleep(config_service.loop_delay_seconds)

    except Exception as main_e:
        logging.critical(f"Critical error in main bot loop: {main_e}", exc_info=True, extra={'event': 'bot_critical_error', 'error_message': str(main_e)})
    finally:
        if application and application.running:
            await application.stop()
            await application.shutdown()
            logging.info("Telegram Application stopped cleanly.", extra={'event': 'telegram_app_stop', 'status': 'success'})
        logging.info("Vinted Deal Finder Bot Stopped", extra={'event': 'bot_stop'})


if __name__ == "__main__":
    # Ensure DB is initialized before starting the bot
    db_manager.initialize_db() # Call initialize_db here

    # For demonstration, ensure a user and a search config exist
    test_chat_id = config_service.telegram_chat_id if config_service.telegram_chat_id != "VOTRE_TOKEN_TELEGRAM" else "123456789"
    user_id = user_repo.add_user(telegram_chat_id=test_chat_id, username="bot_admin")
    if user_id:
        # Add default search configs if none exist for this user
        existing_configs = search_config_repo.get_all_active_search_configurations()
        if not existing_configs:
            search_config_repo.add_search_configuration(user_id, "https://www.vinted.fr/vetements?search_text=robe&catalog_ids[]=1&price_from=10&price_to=50&currency=EUR")
            search_config_repo.add_search_configuration(user_id, "https://www.vinted.fr/vetements?search_text=sneakers&catalog_ids[]=15&price_from=20&price_to=100&currency=EUR")
            logging.info("Added default search configurations for the test user.", extra={'event': 'default_configs_added', 'user_id': user_id})
    else:
        logging.error("Could not add or retrieve test user for initial setup.", extra={'event': 'user_setup_error', 'chat_id': test_chat_id})

    # Conditionally run or await the bot based on existing event loop
    try:
        loop = asyncio.get_event_loop()
        if loop.is_running():
            # If a loop is already running, schedule the task
            loop.create_task(run_bot())
        else:
            # If no loop is running, create and run a new one
            asyncio.run(run_bot())
    except RuntimeError as e:
        logging.error(f"Failed to start bot due to event loop issue: {e}", exc_info=True, extra={'event': 'asyncio_runtime_error', 'error_message': str(e)})
        # Fallback for environments where a loop might be running but not accessible via get_event_loop()
        import nest_asyncio
        nest_asyncio.apply()
        asyncio.run(run_bot())
