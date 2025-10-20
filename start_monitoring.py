#!/usr/bin/env python3
"""
Script to start the Discord monitoring service
"""
import os
import sys
import subprocess
import time
from pathlib import Path

def install_requirements():
    """Install required packages if not already installed."""
    try:
        import requests
        import openai
        import loguru
        import dotenv
        print("All requirements already installed.")
    except ImportError:
        print("Installing requirements...")
        subprocess.check_call([sys.executable, "-m", "pip", "install", "-r", "requirements.txt"])
        print("Requirements installed successfully.")

def check_env_file():
    """Check if .env file exists and has required variables."""
    env_path = Path(".env")
    if not env_path.exists():
        print("Error: .env file not found!")
        print("Please create a .env file with your configuration.")
        return False
    
    # Check if required variables are set
    required_vars = ["DISCORD_TOKEN", "OPENAI_API_KEY", "TELEGRAM_BOT_TOKEN", "TELEGRAM_CHAT_ID"]
    with open(env_path, "r") as f:
        content = f.read()
        
    missing_vars = []
    for var in required_vars:
        if var not in content or "your_" in content:
            missing_vars.append(var)
    
    if missing_vars:
        print(f"Warning: The following required variables are missing or not configured in .env: {missing_vars}")
        print("Please update your .env file with valid values.")
        return False
    
    return True

def start_monitoring():
    """Start the Discord monitoring service."""
    print("Starting Discord Channel Monitor...")
    
    # Change to the script directory
    script_dir = Path(__file__).parent.absolute()
    os.chdir(script_dir)
    
    # Install requirements
    install_requirements()
    
    # Check environment configuration
    if not check_env_file():
        response = input("Do you want to continue anyway? (y/N): ")
        if response.lower() != 'y':
            return
    
    # Start the monitoring service
    try:
        from main import main
        main()
    except KeyboardInterrupt:
        print("\nMonitoring service stopped by user.")
    except Exception as e:
        print(f"Error starting monitoring service: {e}")

if __name__ == "__main__":
    start_monitoring()