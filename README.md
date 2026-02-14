# max_to_telegram

A bot for [Max messenger](https://max.ru) that forwards all incoming messages to Telegram.

When the bot is added to a conversation in Max, it automatically sends every new
message to the configured Telegram chat in real time.

## Features

- Receives messages via Max Bot API long polling
- Forwards text messages, attachment summaries, and system events to Telegram
- Lightweight — uses only `aiohttp` (no heavy frameworks)
- Easy configuration via environment variables

## Requirements

- Python 3.10+
- A Max bot token (create a bot via **@MaxMasterBot** in Max messenger)
- A Telegram bot token (create a bot via **@BotFather** in Telegram)
- A Telegram chat ID where messages will be forwarded

## Setup

1. **Clone the repository**

   ```bash
   git clone https://github.com/SubFearix/max_to_telegram.git
   cd max_to_telegram
   ```

2. **Create a virtual environment** (optional but recommended)

   ```bash
   python -m venv venv
   source venv/bin/activate
   ```

3. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**

   ```bash
   cp .env.example .env
   ```

   Edit `.env` and fill in:
   - `MAX_BOT_TOKEN` — your Max bot token
   - `TELEGRAM_BOT_TOKEN` — your Telegram bot token
   - `TELEGRAM_CHAT_ID` — destination Telegram chat ID

5. **Run the bot**

   ```bash
   python main.py
   ```

## How It Works

1. The bot connects to the Max Bot API using long polling.
2. When added to a Max conversation, it receives `bot_added` and
   `message_created` updates.
3. Each incoming message is formatted and forwarded to the specified
   Telegram chat via the Telegram Bot API.

## Running Tests

```bash
pip install pytest pytest-asyncio
pytest tests/
```

## License

MIT