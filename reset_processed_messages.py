#!/usr/bin/env python3
"""
Script to reset processed messages history
"""
import json
import os

def reset_processed_messages():
    """Reset the processed messages history."""
    processed_file = "processed_messages.json"
    
    if os.path.exists(processed_file):
        # Read current processed messages
        with open(processed_file, "r") as f:
            processed_messages = json.load(f)
        
        print(f"Found {len(processed_messages)} processed messages")
        
        # Backup the file
        backup_file = f"{processed_file}.backup"
        with open(backup_file, "w") as f:
            json.dump(processed_messages, f)
        
        print(f"Backup created: {backup_file}")
        
        # Clear the file
        with open(processed_file, "w") as f:
            json.dump({}, f)
        
        print("Processed messages history cleared")
    else:
        print("No processed messages file found")
        # Create empty file
        with open(processed_file, "w") as f:
            json.dump({}, f)
        print("Created empty processed messages file")

if __name__ == "__main__":
    reset_processed_messages()