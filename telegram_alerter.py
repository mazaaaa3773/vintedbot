import asyncio
import re
import logging
from telegram import InlineKeyboardMarkup, InlineKeyboardButton
from telegram.error import TelegramError
from tenacity import retry, wait_exponential, stop_after_attempt

# Max retries for Telegram API calls
MAX_TELEGRAM_RETRIES = 3
DEFAULT_RETRY_AFTER = 5  # seconds

logger = logging.getLogger(__name__)


# --- Telegram Alert Module ---
@retry(
    wait=wait_exponential(multiplier=1, min=DEFAULT_RETRY_AFTER, max=60),
    stop=stop_after_attempt(MAX_TELEGRAM_RETRIES),
    retry=lambda e: isinstance(e, TelegramError),
    reraise=True
)
async def send_telegram_alert(application, chat_id, item, estimated_market_price, is_good_deal_flag):
    """Sends an alert message to Telegram with item details and photo, without Markdown."""
    if not chat_id or chat_id == "YOUR_DUMMY_CHAT_ID":
        logger.error("Telegram chat ID not configured. Cannot send alert.")
        return

    if not application:
        logger.error("Telegram Application not initialized. Cannot send alert.")
        return

    bot = application.bot

    # Extract price
    vinted_price = 0.0
    try:
        price_match = re.search(r'(\d+[.,]\d{1,2}|\d+)', str(getattr(item, "price", "")))
        if price_match:
            vinted_price = float(price_match.group(1).replace(",", "."))
    except:
        pass

    # Prepare simple plain-text message (NO MARKDOWN)
    title = str(getattr(item, "title", "Unknown"))
    url = str(getattr(item, "url", ""))
    currency = str(getattr(item, "currency", "EUR"))
    condition = str(getattr(item, "status", "unknown")).replace("_", " ").title()

    lines = []

    if is_good_deal_flag:
        lines.append("🚀 NEW VINTED DEAL ALERT! 🚀\n")
    else:
        lines.append("🔔 Vinted Item Update 🔔\n")

    lines.append(f"👕 Title: {title}")
    lines.append(f"💰 Price: {vinted_price:.2f} {currency}")

    if estimated_market_price:
        lines.append(f"📈 Estimated Market Value: {estimated_market_price:.2f} EUR")

        if estimated_market_price > vinted_price:
            diff = estimated_market_price - vinted_price
            saving = (diff / estimated_market_price) * 100
            lines.append(f"💸 Savings: {saving:.2f}%")
    else:
        lines.append("❓ Estimated Market Value: N/A")

    lines.append(f"⭐ Condition: {condition}")
    lines.append(f"🔗 Vinted Link: {url}")

    alert_message = "\n".join(lines)

    keyboard = [[InlineKeyboardButton("🛍️ Buy Now on Vinted", url=url)]]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        photo = getattr(item, "photo", None)

        if photo:
            await bot.send_photo(
                chat_id=chat_id,
                photo=photo,
                caption=alert_message,
                parse_mode=None,              # 🔥 NO MARKDOWN
                reply_markup=reply_markup,
            )
            logger.info("Alert sent with photo.")
        else:
            await bot.send_message(
                chat_id=chat_id,
                text=alert_message,
                parse_mode=None,              # 🔥 NO MARKDOWN
                reply_markup=reply_markup,
            )
            logger.info("Alert sent (no photo).")

    except TelegramError as e:
        logger.error(f"Telegram error: {e}", exc_info=True)
        raise
    except Exception as e:
        logger.critical(f"Unexpected error: {e}", exc_info=True)
        raise
