#!/usr/bin/env python3
"""
Production monitoring script for MALAKA bot
Handles restarts, conflicts, and OOM issues
"""

import subprocess
import time
import sys
import logging
import requests
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot_monitor.log'),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger(__name__)

BOT_TOKEN = "8298956460:AAGH4-hCsAc4myz3ucnDE-2pIUryYDMFkIo"
PYTHON_PATH = r"C:/Users/ALEKO/projects/malaka-bot/.venv/Scripts/python.exe"
BOT_SCRIPT = "malaka_bot_stable.py"

class BotMonitor:
    def __init__(self):
        self.process = None
        self.restart_count = 0
        self.max_restarts = 5
        self.running = True
        self.last_restart = None
        
    def clear_telegram_connection(self):
        """Clear any existing Telegram connections"""
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/deleteWebhook"
            response = requests.get(url, timeout=10)
            logger.info(f"Webhook cleared: {response.json()}")
            
            # Wait a bit for Telegram to process
            time.sleep(3)
            
        except Exception as e:
            logger.error(f"Failed to clear webhook: {e}")
    
    def check_bot_health(self):
        """Check if bot is responding"""
        try:
            url = f"https://api.telegram.org/bot{BOT_TOKEN}/getMe"
            response = requests.get(url, timeout=10)
            return response.status_code == 200
        except:
            return False
    
    def run_bot(self):
        """Run bot with monitoring and restart logic"""
        logger.info("Starting MALAKA Bot Monitor")
        
        # Clear any existing connections first
        self.clear_telegram_connection()
        
        while self.running and self.restart_count < self.max_restarts:
            try:
                now = datetime.now()
                
                # Prevent rapid restarts
                if self.last_restart and (now - self.last_restart).seconds < 30:
                    logger.info("Waiting before restart to prevent conflicts...")
                    time.sleep(30)
                
                logger.info(f"Starting bot (attempt {self.restart_count + 1}/{self.max_restarts})")
                
                # Start bot process
                self.process = subprocess.Popen(
                    [PYTHON_PATH, BOT_SCRIPT],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1
                )
                
                # Monitor process
                consecutive_conflicts = 0
                while self.running:
                    if self.process.poll() is not None:
                        break
                    
                    # Read output
                    try:
                        line = self.process.stdout.readline()
                        if line:
                            print(line.strip())
                            
                            # Check for specific errors
                            if "Conflict:" in line:
                                consecutive_conflicts += 1
                                if consecutive_conflicts > 3:
                                    logger.warning("Too many conflicts, restarting...")
                                    self.process.terminate()
                                    break
                            elif "Application started" in line:
                                consecutive_conflicts = 0
                                logger.info("Bot started successfully!")
                            elif "OOM" in line or "memory" in line.lower():
                                logger.warning("Memory issue detected")
                    except:
                        pass
                    
                    time.sleep(0.5)
                
                # Handle process exit
                return_code = self.process.poll()
                if return_code != 0 and self.running:
                    logger.error(f"Bot crashed with return code {return_code}")
                    self.restart_count += 1
                    self.last_restart = datetime.now()
                    
                    # Clear connections before restart
                    if consecutive_conflicts > 0:
                        logger.info("Clearing Telegram connections due to conflicts...")
                        self.clear_telegram_connection()
                    
                    if self.restart_count < self.max_restarts:
                        wait_time = min(60, 10 * self.restart_count)  # Exponential backoff
                        logger.info(f"Restarting in {wait_time} seconds...")
                        time.sleep(wait_time)
                    else:
                        logger.error("Max restart attempts reached. Giving up.")
                        break
                else:
                    logger.info("Bot stopped normally")
                    break
                    
            except KeyboardInterrupt:
                logger.info("Monitor stopped by user")
                self.running = False
                if self.process:
                    self.process.terminate()
                break
            except Exception as e:
                logger.error(f"Error in monitor: {e}")
                self.restart_count += 1
                if self.restart_count < self.max_restarts:
                    time.sleep(30)
                else:
                    break
        
        logger.info("Bot monitor stopped")

def main():
    monitor = BotMonitor()
    monitor.run_bot()

if __name__ == "__main__":
    main()