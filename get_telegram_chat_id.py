#!/usr/bin/env python3
"""
Script to get Telegram chat ID
"""

import requests
import os
import sys
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from config import TELEGRAM_BOT_TOKEN

def test_bot_token():
    """Test if the bot token is valid"""
    try:
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getMe"
        response = requests.get(url, timeout=10)
        data = response.json()
        
        if data.get("ok"):
            bot_name = data["result"].get("first_name", "Unknown")
            print(f"Bot token is valid. Bot name: {bot_name}")
            return True
        else:
            print(f"Invalid bot token. Error: {data.get('description')}")
            return False
    except Exception as e:
        print(f"Error testing bot token: {e}")
        return False

def get_chat_id():
    """Get chat ID from the bot updates"""
    try:
        print("Getting Telegram chat ID...")
        print("Make sure you've sent a message to your bot before running this script!")
        
        url = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/getUpdates"
        
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        
        data = response.json()
        if data.get("ok"):
            updates = data.get("result", [])
            if updates:
                # Look for the most recent message with a chat ID
                for update in reversed(updates):
                    if "message" in update and "chat" in update["message"]:
                        chat = update["message"]["chat"]
                        chat_id = chat["id"]
                        chat_type = chat.get("type", "unknown")
                        chat_title = chat.get("title", chat.get("username", "Unknown"))
                        print(f"Found chat:")
                        print(f"  Chat ID: {chat_id}")
                        print(f"  Chat Type: {chat_type}")
                        print(f"  Chat Title/Username: {chat_title}")
                        print(f"Update your .env file with: TELEGRAM_CHAT_ID={chat_id}")
                        return chat_id
                
                print("No valid chat found in updates.")
                return None
            else:
                print("No messages found. Please send a message to your bot first!")
                print("Steps to get chat ID:")
                print("1. Open Telegram")
                print("2. Search for your bot by username")
                print("3. Send any message to the bot (like 'hello')")
                print("4. Run this script again")
                return None
        else:
            print(f"Telegram API error: {data.get('description')}")
            if data.get('error_code') == 404:
                print("This usually means your bot token is incorrect.")
                print("Please check your TELEGRAM_BOT_TOKEN in the .env file.")
            return None
            
    except Exception as e:
        print(f"Error getting chat ID: {e}")
        return None

def main():
    """Main function to test bot and get chat ID"""
    print("Telegram Chat ID Finder")
    print("=" * 30)
    
    # First test the bot token
    if not test_bot_token():
        print("\nCannot proceed without a valid bot token.")
        return
    
    print()
    # Then try to get chat ID
    get_chat_id()

if __name__ == "__main__":
    main()