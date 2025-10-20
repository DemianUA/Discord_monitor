import asyncio
import random
import time
from typing import List, Dict, Optional
import requests
# Use absolute imports instead of relative imports
from models import DiscordAccount, Message, ChannelInfo
from logger_module import logger


class DiscordClient:
    BASE_URL = "https://discord.com/api/v9"

    def __init__(self, account: DiscordAccount):
        self.account = account
        self.headers = {
            **account.headers,
            "authorization": account.token
        }
        self.proxies = None
        
        # Set up proxies if configured
        if account.proxy:
            self.proxies = {
                "http": account.proxy.url,
                "https": account.proxy.url
            }
            logger.debug(f"Using proxy: {account.proxy.host}:{account.proxy.port}")
        # Check for proxy configuration from environment
        elif self._has_proxy_config():
            proxy_url = self._build_proxy_url()
            self.proxies = {
                "http": proxy_url,
                "https": proxy_url
            }
            logger.debug(f"Using proxy from environment: {proxy_url}")
            
        logger.debug("DiscordClient initialized")

    def _has_proxy_config(self) -> bool:
        """Check if proxy configuration exists in environment variables."""
        try:
            import config
            return bool(config.DISCORD_PROXY_HOST and config.DISCORD_PROXY_PORT)
        except ImportError:
            return False

    def _build_proxy_url(self) -> str:
        """Build proxy URL from environment configuration."""
        try:
            import config
            if config.DISCORD_PROXY_USERNAME and config.DISCORD_PROXY_PASSWORD:
                return f"{config.DISCORD_PROXY_PROTOCOL}://{config.DISCORD_PROXY_USERNAME}:{config.DISCORD_PROXY_PASSWORD}@{config.DISCORD_PROXY_HOST}:{config.DISCORD_PROXY_PORT}"
            else:
                return f"{config.DISCORD_PROXY_PROTOCOL}://{config.DISCORD_PROXY_HOST}:{config.DISCORD_PROXY_PORT}"
        except ImportError:
            return ""

    def get_channel_messages(self, channel_id: str, limit: int = 10, after_message_id: Optional[str] = None, before_message_id: Optional[str] = None) -> List[Message]:
        """
        Get messages from a specific channel.
        
        Args:
            channel_id: The ID of the channel to fetch messages from
            limit: Number of messages to fetch (max 100)
            after_message_id: Fetch messages after this message ID
            before_message_id: Fetch messages before this message ID
            
        Returns:
            List of Message objects
        """
        logger.debug(f"get_channel_messages: requesting messages from channel {channel_id}")
        url = f"{self.BASE_URL}/channels/{channel_id}/messages"
        params = {"limit": limit}
        
        if after_message_id:
            params["after"] = after_message_id
        if before_message_id:
            params["before"] = before_message_id
            
        try:
            resp = requests.get(url, headers=self.headers, params=params, timeout=10, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()
            logger.debug(f"Received {len(data)} messages from Discord channel {channel_id}")
            
            messages = []
            for msg_data in data:
                # Skip empty messages
                if not msg_data.get('content', '').strip():
                    continue
                    
                message = Message(
                    id=msg_data['id'],
                    content=msg_data.get('content', ''),
                    author_id=msg_data['author']['id'],
                    author_name=msg_data['author']['username'],
                    channel_id=channel_id,
                    timestamp=msg_data.get('timestamp', str(time.time())),
                    referenced_message_id=msg_data.get('referenced_message', {}).get('id') if msg_data.get('referenced_message') else None
                )
                messages.append(message)
                
            return messages
        except Exception as e:
            logger.error(f"Error while getting messages from channel {channel_id}: {e}")
            return []

    def get_channel_info(self, channel_id: str) -> Optional[Dict]:
        """
        Get information about a specific channel.
        
        Args:
            channel_id: The ID of the channel to get info for
            
        Returns:
            Dictionary with channel information or None if error
        """
        logger.debug(f"get_channel_info: requesting info for channel {channel_id}")
        url = f"{self.BASE_URL}/channels/{channel_id}"
        
        try:
            resp = requests.get(url, headers=self.headers, timeout=10, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()
            logger.debug(f"Received channel info for {channel_id}")
            return data
        except Exception as e:
            logger.error(f"Error while getting channel info for {channel_id}: {e}")
            return None

    async def simulate_typing(self, channel_id: str, duration: float):
        """
        Simulate typing in a channel to appear more human-like.
        
        Args:
            channel_id: The ID of the channel to simulate typing in
            duration: How long to simulate typing for (in seconds)
        """
        typing_url = f"{self.BASE_URL}/channels/{channel_id}/typing"
        start_time = time.time()
        
        while time.time() - start_time < duration:
            try:
                resp = requests.post(
                    typing_url, 
                    headers=self.headers, 
                    data='',
                    timeout=10, 
                    proxies=self.proxies
                )
                resp.raise_for_status()
                logger.debug(f"Typing emulated in channel_id={channel_id}, status_code={resp.status_code}")
                
                remaining = duration - (time.time() - start_time)
                await asyncio.sleep(min(8.0, remaining))
                
            except Exception as e:
                logger.error(f"Error while simulating typing: {e}")
                break

    def get_user_info(self, user_id: str) -> Optional[Dict]:
        """
        Get information about a specific user.
        
        Args:
            user_id: The ID of the user to get info for
            
        Returns:
            Dictionary with user information or None if error
        """
        logger.debug(f"get_user_info: requesting info for user {user_id}")
        url = f"{self.BASE_URL}/users/{user_id}"
        
        try:
            resp = requests.get(url, headers=self.headers, timeout=10, proxies=self.proxies)
            resp.raise_for_status()
            data = resp.json()
            logger.debug(f"Received user info for {user_id}")
            return data
        except Exception as e:
            logger.error(f"Error while getting user info for {user_id}: {e}")
            return None