"""
RustChain Telegram Bot
A Telegram bot for querying RustChain blockchain data.

Commands:
- /balance <miner_id> - Get balance for a miner
- /miners - List top miners by balance
- /price - Get RTC price info
- /health - Check RustChain node health

Author: Bounty Hunter
Reward: 10 RTC ($1.00)
"""

import os
import asyncio
import aiohttp
from datetime import datetime
from dotenv import load_dotenv
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# Load environment variables
load_dotenv()

# Configuration
RUSTCHAIN_API = os.getenv("RUSTCHAIN_API", "http://localhost:5000")
TELEGRAM_TOKEN = os.getenv("TELEGRAM_TOKEN")

if not TELEGRAM_TOKEN:
    raise ValueError("TELEGRAM_TOKEN environment variable is required")

async def fetch_api(endpoint: str) -> dict:
    """Fetch data from RustChain API"""
    try:
        async with aiohttp.ClientSession() as session:
            async with session.get(f"{RUSTCHAIN_API}{endpoint}", timeout=10) as resp:
                if resp.status == 200:
                    return await resp.json()
                return {"error": f"API returned {resp.status}"}
    except asyncio.TimeoutError:
        return {"error": "Request timeout"}
    except Exception as e:
        return {"error": str(e)}

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /start command"""
    welcome_text = """
🦅 *Welcome to RustChain Bot!*

Query RustChain blockchain data with these commands:

💰 /balance `<miner_id>` - Get miner balance
⛏️ /miners - List top miners
📊 /price - Get RTC price info
🏥 /health - Check node health

Powered by RustChain
    """
    await update.message.reply_text(welcome_text, parse_mode="Markdown")

async def balance_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /balance command"""
    if not context.args:
        await update.message.reply_text(
            "❌ Please provide a miner ID.\n\nUsage: `/balance <miner_id>`",
            parse_mode="Markdown"
        )
        return
    
    miner_id = context.args[0]
    
    # Show typing indicator
    await update.message.chat.send_action(action="typing")
    
    data = await fetch_api(f"/wallet/balance?miner_id={miner_id}")
    
    if "error" in data:
        await update.message.reply_text(f"❌ Error: {data['error']}")
        return
    
    if not data.get("ok"):
        await update.message.reply_text(f"❌ {data.get('error', 'Unknown error')}")
        return
    
    response = f"""
💰 *Balance for `{data['miner_id']}`*

💵 Amount: *{data['amount_rtc']:.6f} RTC*
📊 Raw: {data['amount_i64']:,} i64

_Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_
    """
    
    await update.message.reply_text(response, parse_mode="Markdown")

async def miners_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /miners command"""
    # Show typing indicator
    await update.message.chat.send_action(action="typing")
    
    data = await fetch_api("/api/balances")
    
    if "error" in data:
        await update.message.reply_text(f"❌ Error: {data['error']}")
        return
    
    balances = data.get("balances", [])
    top_miners = sorted(balances, key=lambda x: x.get("amount_i64", 0), reverse=True)[:10]
    
    response_lines = ["⛏️ *Top Miners by Balance*\n"]
    
    for i, miner in enumerate(top_miners, 1):
        miner_id = miner.get("miner_id", "Unknown")[:15]
        amount = miner.get("amount_rtc", 0)
        response_lines.append(f"{i}. `{miner_id}` - {amount:.4f} RTC")
    
    response_lines.append(f"\n_Showing top {len(top_miners)} of {len(balances)} miners_")
    
    await update.message.reply_text("\n".join(response_lines), parse_mode="Markdown")

async def price_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /price command - Get RTC price info"""
    # Show typing indicator
    await update.message.chat.send_action(action="typing")
    
    # Note: This would typically fetch from a price API
    # For now, we'll return a placeholder with node stats
    data = await fetch_api("/health")
    
    if "error" in data:
        await update.message.reply_text(f"❌ Error: {data['error']}")
        return
    
    response = f"""
📊 *RustChain Network Stats*

🌐 Status: {data.get('status', 'Unknown').upper()}
📈 Block Height: {data.get('height', 'N/A')}
🗓️ Epoch: {data.get('epoch', 'N/A')}
⛏️ Active Miners: {data.get('miners', 'N/A')}

_Note: RTC price data would be fetched from exchange APIs in production_
    """
    
    await update.message.reply_text(response, parse_mode="Markdown")

async def health_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /health command"""
    # Show typing indicator
    await update.message.chat.send_action(action="typing")
    
    data = await fetch_api("/health")
    
    if "error" in data:
        await update.message.reply_text(f"❌ Node appears offline: {data['error']}")
        return
    
    status = data.get("status", "unknown")
    status_emoji = "🟢" if status == "ok" else "🔴"
    
    response_lines = [
        f"🏥 *Node Health*\n",
        f"{status_emoji} Status: *{status.upper()}*"
    ]
    
    if "height" in data:
        response_lines.append(f"📈 Block Height: {data['height']}")
    if "epoch" in data:
        response_lines.append(f"🗓️ Epoch: {data['epoch']}")
    if "miners" in data:
        response_lines.append(f"⛏️ Active Miners: {data['miners']}")
    
    response_lines.append(f"\n_Last check: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}_")
    
    await update.message.reply_text("\n".join(response_lines), parse_mode="Markdown")

async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle /help command"""
    help_text = """
🦅 *RustChain Bot Help*

*Commands:*
/start - Welcome message
/balance `<miner_id>` - Get miner balance
/miners - List top 10 miners
/price - Get network stats
/health - Check node health
/help - Show this help

*Examples:*
`/balance dual-g4-125`
`/miners`
`/health`

Powered by RustChain
    """
    await update.message.reply_text(help_text, parse_mode="Markdown")

async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Handle errors"""
    print(f"Error: {context.error}")
    if update and update.message:
        await update.message.reply_text("❌ An error occurred. Please try again later.")

def main():
    """Main entry point"""
    # Create application
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Add command handlers
    application.add_handler(CommandHandler("start", start_command))
    application.add_handler(CommandHandler("balance", balance_command))
    application.add_handler(CommandHandler("miners", miners_command))
    application.add_handler(CommandHandler("price", price_command))
    application.add_handler(CommandHandler("health", health_command))
    application.add_handler(CommandHandler("help", help_command))
    
    # Add error handler
    application.add_error_handler(error_handler)
    
    print("🦅 RustChain Telegram Bot is starting...")
    print(f"API endpoint: {RUSTCHAIN_API}")
    
    # Run the bot
    application.run_polling(allowed_updates=Update.ALL_TYPES)

if __name__ == "__main__":
    main()
