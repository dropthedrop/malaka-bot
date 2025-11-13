#!/usr/bin/env python3
"""
Debug version of MALAKA bot - simplified to identify issues
"""
import logging
import os
from telegram import Update
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes

# Setup logging
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Bot token
BOT_TOKEN = "8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo"

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Simple start command"""
    await update.effective_message.reply_text("🇬🇷 MALAKA Bot is working!")

async def test(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Test command"""
    await update.effective_message.reply_text("Test successful! 🎉")

def main():
    """Main function"""
    try:
        logger.info("Creating bot application...")
        app = ApplicationBuilder().token(BOT_TOKEN).build()
        
        logger.info("Adding handlers...")
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("test", test))
        
        logger.info("MALAKA bot is starting polling...")
        app.run_polling(drop_pending_updates=True)
        
    except Exception as e:
        logger.error(f"Bot failed: {e}")
        logger.exception("Full error:")
        raise

if __name__ == "__main__":
    main()