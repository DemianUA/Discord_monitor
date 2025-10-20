import requests
from typing import Optional

# Use absolute imports instead of relative imports
from logger_module import logger


class TelegramNotifier:
    def __init__(self, bot_token: str, chat_id: str):
        self.bot_token = bot_token
        self.chat_id = chat_id
        self.base_url = f"https://api.telegram.org/bot{bot_token}"
        
        logger.debug(f"TelegramNotifier initialized for chat_id={chat_id}")

    def send_message(self, message: str, parse_mode: str = None) -> bool:
        """
        Send a message to the configured Telegram chat.
        
        Args:
            message: The message text to send
            parse_mode: The parse mode for the message (Markdown, HTML, or None)
            
        Returns:
            True if successful, False otherwise
        """
        logger.debug(f"Sending Telegram message: {message[:50]}...")
        
        # Truncate message if it's too long
        if len(message) > 4000:
            message = message[:4000] + "... (message truncated)"
        
        url = f"{self.base_url}/sendMessage"
        payload = {
            "chat_id": self.chat_id,
            "text": message
        }
        
        # Only add parse_mode if it's explicitly specified
        if parse_mode:
            payload["parse_mode"] = parse_mode
        
        try:
            response = requests.post(url, json=payload, timeout=10)
            logger.debug(f"Telegram response status: {response.status_code}")
            
            if response.status_code == 200:
                result = response.json()
                if result.get("ok"):
                    logger.info("Telegram message sent successfully")
                    return True
                else:
                    logger.error(f"Telegram API error: {result.get('description')}")
                    logger.error(f"Full response: {result}")
                    return False
            else:
                logger.error(f"Telegram API HTTP error {response.status_code}: {response.text}")
                return False
                
        except requests.exceptions.RequestException as e:
            logger.error(f"Network error sending Telegram message: {e}")
            logger.error(f"Request payload: {payload}")
            return False
        except Exception as e:
            logger.error(f"Error sending Telegram message: {e}")
            logger.error(f"Request payload: {payload}")
            return False

    def send_formatted_message(self, title: str, content: str, channel_info: str = None) -> bool:
        """
        Send a formatted message to Telegram with title and content.
        
        Args:
            title: The title/header for the message
            content: The main content of the message
            channel_info: Optional channel information
            
        Returns:
            True if successful, False otherwise
        """
        # Format the message for better readability without Markdown
        if channel_info:
            message = f"{title}\n\n{content}\n\n{channel_info}"
        else:
            message = f"{title}\n\n{content}"
            
        return self.send_message(message)

    def test_connection(self) -> bool:
        """
        Test the connection to the Telegram bot.
        
        Returns:
            True if successful, False otherwise
        """
        logger.debug("Testing Telegram connection...")
        
        url = f"{self.base_url}/getMe"
        
        try:
            response = requests.get(url, timeout=10)
            response.raise_for_status()
            
            result = response.json()
            if result.get("ok"):
                logger.info(f"Telegram connection successful. Bot name: {result.get('result', {}).get('first_name')}")
                return True
            else:
                logger.error(f"Telegram API error: {result.get('description')}")
                return False
                
        except Exception as e:
            logger.error(f"Error testing Telegram connection: {e}")
            return False