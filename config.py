import os
from dotenv import load_dotenv

load_dotenv()

# Bot & Site Configuration
BOT_TOKEN = os.getenv("BOT_TOKEN")
TAMILMV_URL = os.getenv("TAMILMV_URL", "https://1tamilmv.com")
RSS_FEED_URL = f"{TAMILMV_URL}/index.php?/discover/all.xml/"

# Channel to auto-post new releases (optional)
TARGET_CHANNEL_ID = os.getenv("TARGET_CHANNEL_ID")  # e.g., -1001234567890

# Scraper Settings
REQUEST_TIMEOUT = 30
HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept-Language": "en-US,en;q=0.9",
}
