# Discord Crypto Tracker Bot

A Discord bot that tracks cryptocurrency prices and sends price alerts using the CoinGecko API.

## Features

- **Price Checks**: Get real-time cryptocurrency prices with 24h change and market cap
- **Search**: Find cryptocurrencies by name or symbol
- **Compare**: Compare two cryptocurrencies side-by-side
- **Top Cryptos**: View the top cryptocurrencies by market cap
- **Price Alerts**: Set alerts to be notified when a crypto hits your target price

## Prerequisites

- Python 3.8 or higher
- A Discord bot token

## Installation

1. Clone or download this repository

2. Install required packages:
```bash
pip install -r requirements.txt
```

3. Create a `.env` file by copying the example:
```bash
cp .env.example .env
```

4. Get your Discord bot token:
   - Go to the [Discord Developer Portal](https://discord.com/developers/applications)
   - Click "New Application" and give it a name
   - Go to the "Bot" section in the left sidebar
   - Click "Add Bot"
   - Under the bot's username, click "Reset Token" and copy it
   - **Important**: Enable "Message Content Intent" under Privileged Gateway Intents

5. Add your bot token to the `.env` file:
```
DISCORD_BOT_TOKEN=your_token_here
```

6. Invite the bot to your server:
   - In the Developer Portal, go to "OAuth2" > "URL Generator"
   - Select scopes: `bot`
   - Select bot permissions: `Send Messages`, `Embed Links`, `Read Message History`
   - Copy the generated URL and open it in your browser
   - Select your server and authorize the bot

## Running the Bot

Start the bot with:
```bash
python bot.py
```

You should see a message confirming the bot is online.

## Commands

| Command | Description | Example |
|---------|-------------|---------|
| `!price <crypto>` | Get current price and info | `!price bitcoin` |
| `!search <query>` | Search for a cryptocurrency | `!search cardano` |
| `!compare <crypto1> <crypto2>` | Compare two cryptocurrencies | `!compare btc eth` |
| `!top [n]` | Show top N cryptocurrencies (default: 5, max: 10) | `!top 5` |
| `!alert <crypto> <above/below> <price>` | Set a price alert | `!alert btc above 50000` |
| `!alerts` | List your active alerts | `!alerts` |
| `!removealert <number>` | Remove an alert by number | `!removealert 1` |
| `!help` | Show all available commands | `!help` |

## Examples

Get Bitcoin's current price:
```
!price bitcoin
```

Search for a cryptocurrency:
```
!search ethereum
```

Compare Bitcoin and Ethereum:
```
!compare bitcoin ethereum
```

See the top 10 cryptocurrencies:
```
!top 10
```

Set an alert when Bitcoin goes above $50,000:
```
!alert bitcoin above 50000
```

View your active alerts:
```
!alerts
```

Remove your first alert:
```
!removealert 1
```

## Configuration

You can customize the bot behavior in the `.env` file:

- `COMMAND_PREFIX`: The prefix for bot commands (default: `!`)
- `ALERT_CHECK_INTERVAL`: How often to check alerts in seconds (default: `60`)

## Project Structure

```
discord-bot/
├── bot.py                  # Main bot entry point
├── config.py              # Configuration management
├── requirements.txt       # Python dependencies
├── .env                   # Environment variables (create this)
├── .env.example          # Template for .env
├── cogs/
│   ├── crypto.py         # Price check commands
│   └── alerts.py         # Alert system
├── services/
│   └── coingecko.py      # CoinGecko API wrapper
└── utils/
    ├── embeds.py         # Discord embed formatting
    └── validators.py     # Input validation
```

## Notes

- The bot uses the free tier of the CoinGecko API (no API key required)
- Alerts are stored in memory and will be lost if the bot restarts
- You can have up to 10 active alerts per user
- Alerts are checked every 60 seconds by default

## Troubleshooting

**Bot doesn't respond to commands:**
- Make sure you've enabled "Message Content Intent" in the Discord Developer Portal
- Check that the bot has permission to send messages in the channel
- Verify the command prefix is correct (default: `!`)

**"Could not find cryptocurrency" error:**
- Use the `!search` command to find the correct name or ID
- CoinGecko uses specific IDs (e.g., "bitcoin" not "btc")

**Bot crashes on startup:**
- Check that your `.env` file exists and contains a valid bot token
- Ensure all dependencies are installed: `pip install -r requirements.txt`

## License

This project is open source and available under the MIT License.
