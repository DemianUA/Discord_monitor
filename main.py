#!/usr/bin/env python3
"""
Discord Channel Monitor
=======================

This script monitors specified Discord channels for new messages and sends
AI-analyzed summaries to a Telegram chat.

Features:
- Monitors multiple Discord channels
- Uses OpenAI to analyze message content
- Sends formatted summaries to Telegram
- Implements Discord automation detection avoidance
- Configurable monitoring intervals
"""

import os
import sys

# Add the current directory to Python path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# Use absolute imports instead of relative imports
from monitor import DiscordMonitor
from logger_module import logger


def main():
    """Main entry point for the Discord monitor application."""
    logger.info("Starting Discord Channel Monitor")
    
    try:
        # Create logs directory if it doesn't exist
        os.makedirs("logs", exist_ok=True)
        
        # Initialize and run the monitor
        monitor = DiscordMonitor()
        monitor.run()
        
    except KeyboardInterrupt:
        logger.info("Monitor stopped by user")
    except Exception as e:
        logger.error(f"Application error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()