#!/usr/bin/env python3
"""
Cloud deployment runner for MALAKA bot
Handles cloud environment setup and monitoring
"""

import os
import sys
import logging
from pathlib import Path

# Set up logging for cloud
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger(__name__)

def setup_cloud_environment():
    """Setup environment for cloud deployment"""
    # Ensure we have the bot token
    token = os.environ.get("MALAKA_BOT_TOKEN")
    if not token:
        # Fallback to hardcoded token for initial deployment
        token = "8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo"
        logger.warning("Using fallback bot token")
    
    logger.info(f"Bot token configured: {token[:10]}...")
    
    # Set PORT for cloud platforms that require it
    port = os.environ.get("PORT", "8000")
    os.environ["PORT"] = port
    
    logger.info(f"Port set to: {port}")
    
    return token

def main():
    """Main cloud deployment function"""
    try:
        logger.info("🚀 Starting MALAKA Bot for Cloud Deployment")
        
        # Setup environment
        token = setup_cloud_environment()
        
        # Import and run the stable bot
        from malaka_bot_stable import main as bot_main
        logger.info("Starting bot main function...")
        bot_main()
        
    except Exception as e:
        logger.error(f"Cloud deployment failed: {e}")
        logger.exception("Full traceback:")
        sys.exit(1)

if __name__ == "__main__":
    main()