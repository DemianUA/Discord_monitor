import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Discord and Telegram Configuration
DISCORD_TOKEN = os.getenv("DISCORD_TOKEN", "YOUR_DISCORD_TOKEN")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "YOUR_OPENAI_API_KEY")
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-4o-mini")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "YOUR_TELEGRAM_BOT_TOKEN")
TELEGRAM_CHAT_ID = os.getenv("TELEGRAM_CHAT_ID", "YOUR_TELEGRAM_CHAT_ID")

# Security settings
MONITOR_INTERVAL = int(os.getenv("MONITOR_INTERVAL", "900"))  # 15 minutes in seconds
TYPING_MIN_TIME = float(os.getenv("TYPING_MIN_TIME", "1.0"))
TYPING_MAX_TIME = float(os.getenv("TYPING_MAX_TIME", "3.0"))

# Proxy settings
PROXY_FOR_OPENAI_API = os.getenv("PROXY_FOR_OPENAI_API", None)  # Format: "http://username:password@ip:port"

# Discord proxy settings
DISCORD_PROXY_HOST = os.getenv("DISCORD_PROXY_HOST", "")
DISCORD_PROXY_PORT = os.getenv("DISCORD_PROXY_PORT", "")
DISCORD_PROXY_USERNAME = os.getenv("DISCORD_PROXY_USERNAME", "")
DISCORD_PROXY_PASSWORD = os.getenv("DISCORD_PROXY_PASSWORD", "")
DISCORD_PROXY_PROTOCOL = os.getenv("DISCORD_PROXY_PROTOCOL", "http")