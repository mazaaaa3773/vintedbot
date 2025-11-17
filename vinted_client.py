import requests
from pyVinted import Vinted
from tenacity import retry, wait_exponential, stop_after_attempt, retry_if_exception_type
import logging

# Configure a logger for VintedClient
logger = logging.getLogger(__name__)

class VintedAPIError(Exception):
    """Custom exception for Vinted API errors."""
    pass

class VintedClient:
    def __init__(self):
        """Initializes the Vinted client with a patched User-Agent."""
        self._session = requests.Session()
        self._session.headers.update({
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120 Safari/537.36"
            )
        })
        self._vinted = Vinted()
        self._vinted.session = self._session
        logger.info("Vinted client initialized with patched User-Agent.")

    @retry(wait=wait_exponential(multiplier=1, min=4, max=10),
           stop=stop_after_attempt(3),
           retry=retry_if_exception_type(requests.exceptions.RequestException),
           reraise=True)
    def search(self, search_url: str):
        """Wraps the pyVinted search functionality with retry logic."""
        try:
            logger.debug(f"Attempting to search Vinted URL: {search_url}")
            items = self._vinted.items.search(search_url)
            logger.debug(f"Successfully fetched {len(items)} items from {search_url}")
            return items
        except requests.exceptions.RequestException as e:
            logger.warning(f"Vinted API request failed for {search_url}: {e}")
            raise VintedAPIError(f"Failed to fetch Vinted items after retries: {e}") from e

print("vinted_client.py updated with retry mechanism.")
