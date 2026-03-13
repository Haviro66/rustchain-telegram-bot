# RustChain Telegram Bot

A Telegram bot for querying RustChain blockchain data.

## Features

- 🔍 Query miner balances
- ⛏️ List top miners
- 📊 Get network stats (as price placeholder)
- 🏥 Check node health

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `/start` | Welcome message | - |
| `/balance <miner_id>` | Get balance for a miner | `/balance dual-g4-125` |
| `/miners` | List top 10 miners | `/miners` |
| `/price` | Get network stats | `/price` |
| `/health` | Check node health | `/health` |
| `/help` | Show help | `/help` |

## Setup

1. Install dependencies:
```bash
pip install -r requirements.txt
```

2. Create `.env` file:
```env
TELEGRAM_TOKEN=your_telegram_bot_token
RUSTCHAIN_API=http://localhost:5000
```

3. Get Telegram token from [@BotFather](https://t.me/BotFather)

4. Run the bot:
```bash
python rustchain_telegram_bot.py
```

## Reward

- 10 RTC ($1.00)

## API Endpoints Used

- `GET /wallet/balance?miner_id=<id>` - Get miner balance
- `GET /api/balances` - List all balances
- `GET /health` - Check node health

## Requirements

- Python 3.8+
- python-telegram-bot 20.0+
- aiohttp 3.8+

## License

MIT
