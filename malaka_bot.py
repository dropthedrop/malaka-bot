import json
import os
import gc
import logging
import psutil
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Optional

from telegram import Update
from telegram.ext import (
    ApplicationBuilder,
    CommandHandler,
    ContextTypes,
)

# Configure minimal logging to save memory
logging.basicConfig(
    format='%(asctime)s - %(levelname)s - %(message)s',
    level=logging.WARNING  # Only warnings and errors
)

# --------------- CONFIG ---------------

BOT_TOKEN = "8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo"  # Your bot token

RANKS = {
    "rank1": "Baby Malaka (Lvl 1)",
    "rank2": "Junior Malaka (Lvl 2)",
    "rank3": "Certified Malaka (Lvl 3)",
    "rank4": "Mega Malaka (Lvl 4)",
    "rank5": "Grand Malaka (Lvl 5)",
    "rank6": "Supreme Universal Malaka (Lvl 6)",
}

DATA_FILE = Path("malaka_ranks.json")
MAX_USERS = 10000  # Limit to prevent OOM
CLEANUP_DAYS = 30  # Remove users inactive for 30+ days

# Global cache - keep in memory only what's needed
_user_cache: Dict[str, Dict] = {}
_last_cleanup = datetime.now()


def load_ranks() -> Dict[str, Dict]:
    """Load ranks with memory optimization - only load recent users"""
    if not DATA_FILE.exists():
        return {}
    
    try:
        with DATA_FILE.open("r", encoding="utf-8") as f:
            data = json.load(f)
            
        # Clean old entries to prevent memory bloat
        cutoff_date = datetime.now() - timedelta(days=CLEANUP_DAYS)
        cleaned_data = {}
        
        for user_id, user_data in data.items():
            if isinstance(user_data, str):
                # Legacy format - convert to new format
                user_data = {
                    "rank": user_data,
                    "last_active": datetime.now().isoformat()
                }
            
            last_active = datetime.fromisoformat(user_data.get("last_active", datetime.now().isoformat()))
            if last_active > cutoff_date:
                cleaned_data[user_id] = user_data
                
        # Limit total users to prevent OOM
        if len(cleaned_data) > MAX_USERS:
            # Keep only the most recently active users
            sorted_users = sorted(
                cleaned_data.items(),
                key=lambda x: x[1].get("last_active", ""),
                reverse=True
            )
            cleaned_data = dict(sorted_users[:MAX_USERS])
            
        return cleaned_data
    except (json.JSONDecodeError, ValueError) as e:
        logging.error(f"Error loading ranks: {e}")
        return {}


def save_ranks(data: Dict[str, Dict]):
    """Save ranks with atomic write to prevent corruption"""
    try:
        # Write to temp file first, then rename (atomic operation)
        temp_file = DATA_FILE.with_suffix('.tmp')
        with temp_file.open("w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=None)  # No indent to save space
        
        temp_file.replace(DATA_FILE)
        logging.info(f"Saved {len(data)} user ranks")
    except Exception as e:
        logging.error(f"Error saving ranks: {e}")


def get_user_rank(user_id: str) -> Optional[str]:
    """Get user rank with lazy loading"""
    global _user_cache
    
    if user_id not in _user_cache:
        # Load from file only if not in cache
        all_data = load_ranks()
        user_data = all_data.get(user_id, {})
        _user_cache[user_id] = user_data
    
    return _user_cache[user_id].get("rank")


def set_user_rank(user_id: str, rank: str):
    """Set user rank with efficient caching"""
    global _user_cache, _last_cleanup
    
    # Update cache
    _user_cache[user_id] = {
        "rank": rank,
        "last_active": datetime.now().isoformat()
    }
    
    # Periodic cleanup to prevent memory bloat
    if datetime.now() - _last_cleanup > timedelta(minutes=30):
        cleanup_memory()
        _last_cleanup = datetime.now()
    
    # Save only this user's data efficiently
    all_data = load_ranks()
    all_data[user_id] = _user_cache[user_id]
    save_ranks(all_data)


def cleanup_memory():
    """Ultra-aggressive memory cleanup to prevent OOM"""
    global _user_cache
    
    memory_before = psutil.virtual_memory().percent
    
    # Clear cache completely if memory is high
    if memory_before > 85:
        _user_cache.clear()
        logging.warning("Emergency: Cleared entire cache due to high memory usage")
    elif len(_user_cache) > 100:  # Much smaller cache limit
        # Keep only the 50 most recent entries
        recent_items = list(_user_cache.items())[-50:]
        _user_cache = dict(recent_items)
    
    # Multiple garbage collection passes
    for _ in range(3):
        gc.collect()
    
    memory_after = psutil.virtual_memory().percent
    logging.warning(f"Memory cleanup: {memory_before}% -> {memory_after}%. Cache size: {len(_user_cache)}")


# --------------- HANDLERS ---------------

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """ /start in PM or group """
    text = (
        "🇬🇷 Welcome to the MALAKA Rank Bot!\n\n"
        "Use the following commands in the MALAKA group to set your rank:\n"
        "/rank1 – Baby Malaka (Lvl 1)\n"
        "/rank2 – Junior Malaka (Lvl 2)\n"
        "/rank3 – Certified Malaka (Lvl 3)\n"
        "/rank4 – Mega Malaka (Lvl 4)\n"
        "/rank5 – Grand Malaka (Lvl 5)\n"
        "/rank6 – Supreme Universal Malaka (Lvl 6)\n\n"
        "You can check your current rank with /myrank"
    )
    await update.effective_message.reply_text(text)


async def myrank(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    rank = get_user_rank(str(user.id))
    if rank:
        msg = f"Your current MALAKA rank: {rank} 🇬🇷"
    else:
        msg = (
            "You don't have a MALAKA rank yet.\n\n"
            "Set one with /rank1 … /rank6."
        )
    await update.effective_message.reply_text(msg)


async def set_rank(update: Update, context: ContextTypes.DEFAULT_TYPE, rank_key: str):
    """Generic rank setter used by all /rankX commands."""
    user = update.effective_user
    chat = update.effective_chat

    if chat.type not in ("group", "supergroup"):
        await update.effective_message.reply_text(
            "Set your MALAKA rank inside the MALAKA group, not in PM."
        )
        return

    # Check memory before processing
    memory_percent = psutil.virtual_memory().percent
    if memory_percent > 90:
        cleanup_memory()
        logging.warning(f"High memory usage: {memory_percent}%")

    rank_name = RANKS[rank_key]
    set_user_rank(str(user.id), rank_name)

    text = (
        f"{user.mention_html()} you are now a <b>{rank_name}</b> 🇬🇷🔥\n\n"
        "Because deep down… we're all a bit of a malaka."
    )

    await update.effective_message.reply_html(text)


# Wrappers for each /rankX command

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


async def debug_memory(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Debug command to check memory usage"""
    memory = psutil.virtual_memory()
    cache_size = len(_user_cache)
    
    text = (
        f"🔧 Memory Debug:\n"
        f"RAM Usage: {memory.percent:.1f}%\n"
        f"Available: {memory.available / 1024 / 1024:.0f} MB\n"
        f"Cache Size: {cache_size} users\n"
        f"Data File Size: {DATA_FILE.stat().st_size if DATA_FILE.exists() else 0} bytes"
    )
    
    await update.effective_message.reply_text(text)


# --------------- MAIN ---------------

def main():
    token = BOT_TOKEN
    if not token:
        raise RuntimeError("Bot token is not set.")

    # Configure app with minimal memory settings
    app = (
        ApplicationBuilder()
        .token(token)
        .concurrent_updates(1)  # Limit concurrent updates to save memory
        .build()
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("myrank", myrank))
    app.add_handler(CommandHandler("rank1", rank1))
    app.add_handler(CommandHandler("rank2", rank2))
    app.add_handler(CommandHandler("rank3", rank3))
    app.add_handler(CommandHandler("rank4", rank4))
    app.add_handler(CommandHandler("rank5", rank5))
    app.add_handler(CommandHandler("rank6", rank6))
    app.add_handler(CommandHandler("debugmem", debug_memory))

    # Initial memory check
    memory = psutil.virtual_memory()
    print(f"MALAKA bot starting... RAM: {memory.percent:.1f}%")
    
    # Run with minimal polling settings
    app.run_polling(
        poll_interval=2.0,  # Less frequent polling
        timeout=10,  # Shorter timeout
        drop_pending_updates=True  # Don't process old updates
    )


if __name__ == "__main__":
    main()