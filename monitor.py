import asyncio
import json
import time
import requests
from datetime import datetime, timedelta
from typing import Dict, List
# Use absolute imports instead of relative imports
from config import (
    DISCORD_TOKEN, OPENAI_API_KEY, OPENAI_MODEL, 
    TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID, MONITOR_INTERVAL, 
    PROXY_FOR_OPENAI_API, DISCORD_PROXY_HOST, DISCORD_PROXY_PORT,
    DISCORD_PROXY_USERNAME, DISCORD_PROXY_PASSWORD, DISCORD_PROXY_PROTOCOL
)
from models import DiscordAccount, ChannelInfo, Message, DiscordProxyConfig
from discord_client import DiscordClient
from ai_handler import AIHandler
from telegram_notifier import TelegramNotifier
from logger_module import logger


class DiscordMonitor:
    def __init__(self):
        # Load channels to monitor
        self.channels = self._load_channels()
        
        # Initialize Discord proxy config if provided
        proxy_config = None
        if DISCORD_PROXY_HOST and DISCORD_PROXY_PORT:
            proxy_config = DiscordProxyConfig(
                host=DISCORD_PROXY_HOST,
                port=int(DISCORD_PROXY_PORT),
                username=DISCORD_PROXY_USERNAME or None,
                password=DISCORD_PROXY_PASSWORD or None,
                protocol=DISCORD_PROXY_PROTOCOL
            )
        
        # Initialize Discord client
        account = DiscordAccount(
            token=DISCORD_TOKEN,
            headers={
                "authority": "discord.com",
                "accept": "*/*",
                "accept-language": "en-US,en;q=0.9",
                "content-type": "application/json",
                "origin": "https://discord.com",
                "referer": "https://discord.com/channels/@me",
                "sec-ch-ua": '"Not_A Brand";v="8", "Chromium";v="120", "Google Chrome";v="120"',
                "sec-ch-ua-mobile": "?0",
                "sec-ch-ua-platform": '"Windows"',
                "sec-fetch-dest": "empty",
                "sec-fetch-mode": "cors",
                "sec-fetch-site": "same-origin",
                "user-agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "x-debug-options": "bugReporterEnabled",
                "x-discord-locale": "en-US",
                "x-discord-timezone": "America/New_York"
            },
            proxy=proxy_config
        )
        self.discord_client = DiscordClient(account)
        
        # Initialize AI handler
        self.ai_handler = AIHandler(
            api_key=OPENAI_API_KEY,
            model=OPENAI_MODEL,
            proxy=PROXY_FOR_OPENAI_API
        )
        
        # Initialize Telegram notifier
        self.telegram_notifier = TelegramNotifier(TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID)
        
        # Track processed message IDs
        self.processed_messages_file = "processed_messages.json"
        self.processed_message_ids = self._load_processed_messages()
        
        logger.info("DiscordMonitor initialized")

    def _load_channels(self) -> List[ChannelInfo]:
        """Load channels to monitor from channels.json file."""
        try:
            with open("channels.json", "r") as f:
                data = json.load(f)
            
            channels = []
            for channel_data in data.get("channels", []):
                channel = ChannelInfo(
                    id=channel_data["id"],
                    name=channel_data["name"],
                    description=channel_data["description"]
                )
                channels.append(channel)
                
            logger.info(f"Loaded {len(channels)} channels to monitor")
            return channels
        except Exception as e:
            logger.error(f"Error loading channels: {e}")
            return []

    def _load_processed_messages(self) -> Dict[str, float]:
        """Load processed message IDs from file."""
        try:
            with open(self.processed_messages_file, "r") as f:
                return json.load(f)
        except FileNotFoundError:
            return {}
        except Exception as e:
            logger.error(f"Error loading processed messages: {e}")
            return {}

    def _save_processed_messages(self):
        """Save processed message IDs to file."""
        try:
            with open(self.processed_messages_file, "w") as f:
                json.dump(self.processed_message_ids, f)
        except Exception as e:
            logger.error(f"Error saving processed messages: {e}")

    def _is_message_processed(self, message_id: str) -> bool:
        """Check if a message has already been processed."""
        return message_id in self.processed_message_ids

    def _mark_message_as_processed(self, message_id: str):
        """Mark a message as processed."""
        self.processed_message_ids[message_id] = time.time()
        self._save_processed_messages()

    def _is_message_from_last_24_hours(self, message_timestamp: str) -> bool:
        """Check if a message is from the last 24 hours."""
        try:
            # Parse timestamp (Discord uses ISO format)
            msg_time = datetime.fromisoformat(message_timestamp.replace("Z", "+00:00"))
            msg_timestamp = msg_time.timestamp()
            
            # Calculate timestamp for 24 hours ago
            twenty_four_hours_ago = datetime.utcnow() - timedelta(hours=24)
            twenty_four_hours_ago_timestamp = twenty_four_hours_ago.timestamp()
            
            return msg_timestamp >= twenty_four_hours_ago_timestamp
        except Exception as e:
            logger.error(f"Error parsing message timestamp: {e}")
            # Fallback to current time if parsing fails
            return True

    async def monitor_channels(self):
        """Main monitoring loop that checks channels for new messages."""
        logger.info("Starting channel monitoring")
        logger.info(f"Monitoring {len(self.channels)} channels: {[c.name for c in self.channels]}")
        
        # Test Telegram connection
        if not self.telegram_notifier.test_connection():
            logger.error("Failed to connect to Telegram. Exiting.")
            return
            
        # Process messages from last 24 hours on first run
        logger.info("Processing messages from last 24 hours...")
        for channel in self.channels:
            try:
                logger.info(f"Processing channel {channel.name} ({channel.id}) for historical messages")
                # Get channel info to verify it exists
                channel_info = self.discord_client.get_channel_info(channel.id)
                if not channel_info:
                    logger.warning(f"Could not get info for channel {channel.id}")
                    continue
                    
                # Get recent messages (last 50 messages should be enough to cover 24 hours)
                messages = self.discord_client.get_channel_messages(channel.id, limit=50)
                
                if not messages:
                    logger.debug(f"No recent messages in channel {channel.name} ({channel.id})")
                    continue
                
                # Filter messages from last 24 hours
                recent_messages = []
                for msg in messages:
                    if self._is_message_from_last_24_hours(msg.timestamp):
                        recent_messages.append(msg)
                    else:
                        # Since messages are returned in descending order, we can break early
                        break
                
                if not recent_messages:
                    logger.debug(f"No messages from last 24 hours in channel {channel.name} ({channel.id})")
                    continue
                
                # Process messages (only those not already processed)
                logger.info(f"Found {len(recent_messages)} messages from last 24 hours in channel {channel.name}")
                
                # Sort messages by timestamp (oldest first)
                recent_messages.sort(key=lambda m: datetime.fromisoformat(m.timestamp.replace("Z", "+00:00")).timestamp())
                
                processed_count = 0
                for message in recent_messages:
                    if not self._is_message_processed(message.id):
                        await self._process_message(message, channel)
                        self._mark_message_as_processed(message.id)
                        processed_count += 1
                        
                        # Small delay between processing messages to avoid rate limits
                        await asyncio.sleep(1)
                
                logger.info(f"Processed {processed_count} new messages from last 24 hours in channel {channel.name}")
            except Exception as e:
                logger.error(f"Error processing channel {channel.name} ({channel.id}): {e}")
                continue  # Continue with next channel even if this one fails
        
        # Then check for new messages every 15 minutes
        logger.info("Starting continuous monitoring loop...")
        cycle_count = 0
        while True:
            try:
                cycle_count += 1
                logger.info(f"Monitoring cycle #{cycle_count} started")
                logger.debug("Checking channels for new messages...")
                
                channels_processed = 0
                for channel in self.channels:
                    try:
                        logger.debug(f"Checking channel {channel.name} ({channel.id}) for new messages")
                        # Get channel info to verify it exists
                        channel_info = self.discord_client.get_channel_info(channel.id)
                        if not channel_info:
                            logger.warning(f"Could not get info for channel {channel.id}")
                            continue
                            
                        # Get recent messages (last 10 messages)
                        messages = self.discord_client.get_channel_messages(channel.id, limit=10)
                        
                        if not messages:
                            logger.debug(f"No recent messages in channel {channel.name} ({channel.id})")
                            channels_processed += 1
                            continue
                        
                        # Filter messages from last 24 hours
                        recent_messages = []
                        for msg in messages:
                            if self._is_message_from_last_24_hours(msg.timestamp):
                                recent_messages.append(msg)
                            else:
                                # Since messages are returned in descending order, we can break early
                                break
                        
                        if not recent_messages:
                            logger.debug(f"No recent messages from last 24 hours in channel {channel.name} ({channel.id})")
                            channels_processed += 1
                            continue
                        
                        # Process new messages (only those not already processed)
                        logger.debug(f"Found {len(recent_messages)} recent messages from last 24 hours in channel {channel.name}")
                        
                        # Sort messages by timestamp (oldest first)
                        recent_messages.sort(key=lambda m: datetime.fromisoformat(m.timestamp.replace("Z", "+00:00")).timestamp())
                        
                        processed_count = 0
                        for message in recent_messages:
                            if not self._is_message_processed(message.id):
                                await self._process_message(message, channel)
                                self._mark_message_as_processed(message.id)
                                processed_count += 1
                                
                                # Small delay between processing messages to avoid rate limits
                                await asyncio.sleep(1)
                        
                        if processed_count > 0:
                            logger.info(f"Processed {processed_count} new messages in channel {channel.name}")
                        channels_processed += 1
                        
                    except Exception as e:
                        logger.error(f"Error processing channel {channel.name} ({channel.id}): {e}")
                        continue  # Continue with next channel even if this one fails
                
                logger.info(f"Completed monitoring cycle #{cycle_count}. Processed {channels_processed}/{len(self.channels)} channels.")
                logger.debug(f"Waiting {MONITOR_INTERVAL} seconds before next check...")
                await asyncio.sleep(MONITOR_INTERVAL)
                
            except Exception as e:
                logger.error(f"Error in monitoring loop: {e}")
                await asyncio.sleep(60)  # Wait 1 minute before retrying

    async def _process_message(self, message: Message, channel: ChannelInfo):
        """
        Process a new Discord message and send analysis to Telegram.
        
        Args:
            message: The Discord message to process
            channel: The channel the message is from
        """
        logger.info(f"Processing message from {message.author_name} in {channel.name}")
        
        # Skip messages from bots or empty messages
        if not message.content.strip() or message.content.startswith("!"):
            logger.debug("Skipping bot command or empty message")
            return
            
        # Get recent messages for context
        recent_messages = self.discord_client.get_channel_messages(channel.id, limit=5)
        context = [msg.content for msg in recent_messages if msg.id != message.id]
        
        # Generate a response/summary for Telegram (in Ukrainian)
        ukrainian_summary = self.ai_handler.generate_response(message.content, context)
        
        # Format message for Telegram with channel name in the title
        title = f"Нове повідомлення з каналу {channel.name}:"
        
        # Send to Telegram
        success = self.telegram_notifier.send_message(
            message=f"{title}\n\n{ukrainian_summary}"
        )
        
        if success:
            logger.info(f"Sent message analysis to Telegram for message {message.id}")
        else:
            logger.error(f"Failed to send message analysis to Telegram for message {message.id}")

    def run(self):
        """Start the monitoring process."""
        logger.info("Starting Discord monitor...")
        try:
            asyncio.run(self.monitor_channels())
        except KeyboardInterrupt:
            logger.info("Monitor stopped by user")
            # Save processed messages before exiting
            self._save_processed_messages()