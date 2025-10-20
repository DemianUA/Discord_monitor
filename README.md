# Discord Channel Monitor

A Python application that monitors specified Discord channels for new messages, analyzes them using OpenAI, and sends key insights to a Telegram chat.

## Features

- **Multi-channel monitoring**: Monitor multiple Discord channels simultaneously
- **AI-powered analysis**: Uses OpenAI to extract key points from messages
- **Telegram integration**: Sends formatted summaries directly to Telegram
- **Language translation**: Translates English Discord messages to Ukrainian for Telegram
- **Security-focused**: Implements methods to avoid Discord automation detection
- **Configurable**: Easy to configure through JSON and environment variables
- **Proxy support**: Supports proxies for both Discord and OpenAI connections
- **Smart message tracking**: Only processes new messages, no duplicates
- **Time-based filtering**: Only processes messages from the last 24 hours
- **Works offline**: Can be run intermittently, remembers processed messages

## How It Works

### New Intelligent Logic:
1. **First Run**: Processes all messages from the last 24 hours
2. **Subsequent Runs**: Only processes new messages since last run (from last 24 hours)
3. **Continuous Monitoring**: Checks for new messages every 15 minutes
4. **Message Tracking**: Remembers processed messages in `processed_messages.json`
5. **Time Filtering**: Only processes messages from the last 24 hours
6. **Language Processing**: Analyzes English Discord messages and translates summaries to Ukrainian

### Message Processing:
1. The application loads a list of Discord channels to monitor from `channels.json`
2. On first run, it fetches all messages from the last 24 hours
3. On subsequent runs, it only processes new messages from the last 24 hours
4. During continuous monitoring, it checks for new messages every 15 minutes
5. When new messages are found, it:
   - Analyzes English content using OpenAI
   - Extracts key points and creates a concise summary
   - Translates the summary to Ukrainian
   - Sends the Ukrainian summary to a configured Telegram chat in proper format
6. Implements human-like behavior to avoid Discord automation detection:
   - Random delays between operations
   - Proper HTTP headers
   - Rate limit awareness

## Setup

### Prerequisites

- Python 3.8+
- A Discord account token
- An OpenAI API key
- A Telegram bot token and chat ID

### Installation

1. Clone or download this repository
2. Install required packages:
   ```bash
   pip install -r requirements.txt
   ```

### Configuration

1. **Environment Variables**:
   - Copy `.env.example` to `.env`:
     ```bash
     cp .env.example .env
     ```
   - Edit `.env` with your actual tokens and configuration
   - Configure proxy settings if needed

2. **Channels to Monitor**:
   - Edit `channels.json` to include the channels you want to monitor
   - You need the channel IDs (enable Developer Mode in Discord to copy them)
   - See `channels.example.json` for examples

### Running the Application

```bash
python start_monitoring.py
```

## Security Considerations

⚠️ **Important**: Using user account tokens (rather than bot tokens) is against Discord's Terms of Service and may result in account termination. This application is provided for educational purposes only.

To minimize risks if you choose to use it:
- Use a dedicated Discord account
- Don't use your primary account
- Monitor the application's activity
- Be aware that Discord actively detects and bans automation

## Configuration Files

### .env

Contains all the main configuration through environment variables:
- Discord token
- OpenAI API key
- Telegram bot token and chat ID
- Monitoring interval
- Proxy settings for both Discord and OpenAI

### channels.json

Lists the Discord channels to monitor:
```json
{
    "channels": [
        {
            "id": "CHANNEL_ID",
            "name": "Channel Name",
            "description": "Description of channel"
        }
    ]
}
```

## Message Format

Messages sent to Telegram follow this format:
```
Нове повідомлення з каналу [Channel Name]:

1. Оголошені оновлення:
   - [Bullet points of key updates/announcements]

2. Заклик до дії:
   - [Bullet points of calls to action or next steps]
```

## Project Structure

```
discord_monitor/
├── .env.example           # Example environment variables
├── .env                   # Your environment variables (not in version control)
├── channels.example.json  # Example channels configuration
├── channels.json          # Channels to monitor
├── processed_messages.json # Tracks processed messages (auto-generated)
├── INSTALL.md             # Installation guide
├── README.md              # This file
├── __init__.py            # Package initialization
├── ai_handler.py          # OpenAI integration and translation
├── config.py              # Configuration loader
├── discord_client.py      # Discord API client
├── logger_module.py       # Logging setup
├── main.py                # Entry point
├── monitor.py             # Main monitoring logic
├── models.py              # Data models
├── requirements.txt       # Python dependencies
├── start_monitoring.py    # Startup script
├── telegram_notifier.py   # Telegram integration
```

## License

This project is for educational purposes only. Use at your own risk.