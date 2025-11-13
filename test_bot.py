#!/usr/bin/env python3
"""
MALAKA Rank Bot - Testing Version
Works in both PMs and groups for easier testing
"""

import json
import gc
import logging
from pathlib import Path
from datetime import datetime
from typing import Dict

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

# Configure logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --------------- CONFIG ---------------

BOT_TOKEN = "8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo"

RANKS = {
    "rank1": "Baby Malaka (Lvl 1)",
    "rank2": "Junior Malaka (Lvl 2)", 
    "rank3": "Certified Malaka (Lvl 3)",
    "rank4": "Mega Malaka (Lvl 4)",
    "rank5": "Grand Malaka (Lvl 5)",
    "rank6": "Supreme Universal Malaka (Lvl 6)",
}

DATA_FILE = Path("malaka_ranks_test.json")
MAX_USERS = 10000

def load_ranks() -> Dict[str, str]:
    """Load user ranks efficiently"""
    try:
        if not DATA_FILE.exists():
            return {}
        
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
        
        if len(data) > MAX_USERS:
            logger.warning(f"Data file has {len(data)} users, limiting to {MAX_USERS}")
            data = dict(list(data.items())[:MAX_USERS])
        
        return data
    except Exception as e:
        logger.error(f"Error loading ranks: {e}")
        return {}

def save_ranks(data: Dict[str, str]):
    """Save user ranks safely"""
    try:
        if DATA_FILE.exists():
            backup_file = DATA_FILE.with_suffix('.bak')
            DATA_FILE.replace(backup_file)
        
        with DATA_FILE.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        
        gc.collect()
        
    except Exception as e:
        logger.error(f"Error saving ranks: {e}")

# Cache for ranks
_ranks_cache = None
_cache_time = None
CACHE_DURATION = 30

def get_ranks() -> Dict[str, str]:
    """Get ranks with simple caching"""
    global _ranks_cache, _cache_time
    
    now = datetime.now()
    if _ranks_cache is None or _cache_time is None or (now - _cache_time).seconds > CACHE_DURATION:
        _ranks_cache = load_ranks()
        _cache_time = now
    
    return _ranks_cache.copy()

def update_ranks(data: Dict[str, str]):
    """Update ranks and invalidate cache"""
    global _ranks_cache, _cache_time
    
    save_ranks(data)
    _ranks_cache = data.copy()
    _cache_time = datetime.now()

# --------------- HANDLERS ---------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Start command - TESTING VERSION"""
    text = (
        "🇬🇷 Welcome to the MALAKA Rank Bot! (TEST VERSION)\n\n"
        "Use the following commands to set your rank:\n"
        "/rank1 – Baby Malaka (Lvl 1)\n"
        "/rank2 – Junior Malaka (Lvl 2)\n"
        "/rank3 – Certified Malaka (Lvl 3)\n"
        "/rank4 – Mega Malaka (Lvl 4)\n"
        "/rank5 – Grand Malaka (Lvl 5)\n"
        "/rank6 – Supreme Universal Malaka (Lvl 6)\n\n"
        "You can check your current rank with /myrank\n\n"
        "⚠️ NOTE: This test version works in PMs.\n"
        "Production version only works in groups!"
    )
    await update.effective_message.reply_text(text)

async def myrank(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Check user's current rank"""
    user = update.effective_user
    data = get_ranks()
    rank = data.get(str(user.id))
    
    if rank:
        msg = f"🇬🇷 Your current MALAKA rank: **{rank}**\n\nYou're officially a certified malaka! 🎉"
    else:
        msg = (
            "❌ You don't have a MALAKA rank yet.\n\n"
            "Set one with /rank1 … /rank6."
        )
    await update.effective_message.reply_text(msg)

async def set_rank(update: Update, context: ContextTypes.DEFAULT_TYPE, rank_key: str):
    """Generic rank setter - TESTING VERSION (works in PMs)"""
    user = update.effective_user
    chat = update.effective_chat

    # Get current data and update
    data = get_ranks()
    rank_name = RANKS[rank_key]
    data[str(user.id)] = rank_name
    update_ranks(data)

    # Different message based on chat type
    if chat.type == "private":
        text = (
            f"🇬🇷 Congratulations! You are now a **{rank_name}**! 🎉\n\n"
            f"Because deep down… we're all a bit of a malaka.\n\n"
            f"⚠️ NOTE: In production, this only works in groups!"
        )
    else:
        text = (
            f"{user.mention_html()} you are now a <b>{rank_name}</b> 🇬🇷🔥\n\n"
            "Because deep down… we're all a bit of a malaka."
        )

    if chat.type == "private":
        await update.effective_message.reply_text(text)
    else:
        await update.effective_message.reply_html(text)

# Rank command wrappers
async def rank1(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_rank(update, context, "rank1")

async def rank2(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_rank(update, context, "rank2")

async def rank3(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_rank(update, context, "rank3")

async def rank4(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_rank(update, context, "rank4")

async def rank5(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_rank(update, context, "rank5")

async def rank6(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await set_rank(update, context, "rank6")

async def status(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Status command for debugging"""
    data = get_ranks()
    total_users = len(data)
    chat_type = update.effective_chat.type
    
    msg = (
        f"🤖 **MALAKA Bot Status** (TEST VERSION)\n\n"
        f"📊 Total registered users: {total_users}\n"
        f"💬 Current chat type: {chat_type}\n"
        f"🕒 Server time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n"
        f"✅ Bot is working properly!"
    )
    await update.effective_message.reply_text(msg)

# --------------- MAIN ---------------

def main():
    """Main function"""
    try:
        logger.info("Starting MALAKA bot (TEST VERSION)...")
        
        if not BOT_TOKEN:
            raise RuntimeError("Bot token not configured!")
        
        # Create application
        app = ApplicationBuilder().token(BOT_TOKEN).build()
        
        # Add handlers
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("myrank", myrank))
        app.add_handler(CommandHandler("rank1", rank1))
        app.add_handler(CommandHandler("rank2", rank2))
        app.add_handler(CommandHandler("rank3", rank3))
        app.add_handler(CommandHandler("rank4", rank4))
        app.add_handler(CommandHandler("rank5", rank5))
        app.add_handler(CommandHandler("rank6", rank6))
        app.add_handler(CommandHandler("status", status))
        
        logger.info("MALAKA bot (TEST VERSION) is running...")
        app.run_polling(drop_pending_updates=True)
        
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Bot crashed: {e}")
        logger.exception("Full traceback:")
        raise

if __name__ == "__main__":
    main()