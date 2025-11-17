import json
import os

# Import VintedClient from its dedicated module
from vinted_client import VintedClient

PROJECT_ROOT = "vinted_bot"
CONFIG_VINTED_FILE = "config_vinted.json"
CONFIG_TELEGRAM_FILE = "config_telegram.json"

class ConfigService:
    def __init__(self, project_root=PROJECT_ROOT):
        self.project_root = project_root
        self.config_vinted_path = os.path.join(self.project_root, CONFIG_VINTED_FILE)
        self.config_telegram_path = os.path.join(self.project_root, CONFIG_TELEGRAM_FILE)
        os.makedirs(self.project_root, exist_ok=True)

        self._telegram_bot_token = None
        self._telegram_chat_id = None
        self._loop_delay_seconds = 60 # Default value
        self._search_urls = []
        self._vinted_client_instance = None

        self._ensure_config_files_exist()
        self._load_telegram_config()
        self._load_vinted_urls()
        # VintedClient will be instantiated on demand or provided via a getter

    def _ensure_config_files_exist(self):
        """Create default config files if they don't exist."""
        if not os.path.exists(self.config_vinted_path):
            vinted_config_content = {
                "search_urls": [
                    "https://www.vinted.fr/vetements?search_text=robe",
                    "https://www.vinted.fr/vetements?search_text=pantalon"
                ]
            }
            with open(self.config_vinted_path, "w") as f:
                json.dump(vinted_config_content, f, indent=4)
            print(f"✅ Created initial config file: {self.config_vinted_path}")

        if not os.path.exists(self.config_telegram_path):
            telegram_config_content = {
                "telegram_bot_token": "VOTRE_TOKEN_TELEGRAM",
                "loop_delay_seconds": 60,
                "telegram_chat_id": "VOTRE_CHAT_ID_TELEGRAM"
            }
            with open(self.config_telegram_path, "w") as f:
                json.dump(telegram_config_content, f, indent=4)
            print(f"✅ Created initial config file: {self.config_telegram_path}")

    def _load_telegram_config(self):
        """Loads Telegram configuration."""
        try:
            with open(self.config_telegram_path, "r") as f:
                config_telegram = json.load(f)
                self._telegram_bot_token = config_telegram.get("telegram_bot_token")
                self._telegram_chat_id = config_telegram.get("telegram_chat_id")
                self._loop_delay_seconds = config_telegram.get("loop_delay_seconds", self._loop_delay_seconds)
            print("✅ Loaded Telegram config.")
        except Exception as e:
            print(f"❌ Error loading Telegram config: {e}")

    def _load_vinted_urls(self):
        """Loads Vinted search URLs."""
        try:
            with open(self.config_vinted_path, "r") as f:
                config_vinted = json.load(f)
                self._search_urls = config_vinted.get("search_urls", [])
            print("✅ Loaded Vinted search URLs.")
        except Exception as e:
            print(f"❌ Error loading Vinted config: {e}")

    @property
    def telegram_bot_token(self):
        return self._telegram_bot_token

    @property
    def telegram_chat_id(self):
        return self._telegram_chat_id

    @property
    def loop_delay_seconds(self):
        return self._loop_delay_seconds

    @property
    def search_urls(self):
        return self._search_urls

    @property
    def vinted_client(self) -> VintedClient:
        if self._vinted_client_instance is None:
            self._vinted_client_instance = VintedClient()
        return self._vinted_client_instance

print("config_manager.py updated with ConfigService class.")
