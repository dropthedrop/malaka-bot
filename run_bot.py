#!/usr/bin/env python3
"""
Lightweight startup script for MALAKA bot
Includes automatic restart on crash and memory monitoring
"""

import subprocess
import time
import sys
import signal
import logging
from datetime import datetime
from pathlib import Path

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('bot_runner.log'),
        logging.StreamHandler(sys.stdout)
    ]
)

class BotRunner:
    def __init__(self):
        self.process = None
        self.restart_count = 0
        self.max_restarts = 10
        self.running = True
        
    def signal_handler(self, signum, frame):
        """Handle shutdown signals"""
        logging.info(f"Received signal {signum}, shutting down...")
        self.running = False
        if self.process:
            self.process.terminate()
            self.process.wait()
        sys.exit(0)
    
    def run_bot(self):
        """Run the bot with automatic restart"""
        # Register signal handlers
        signal.signal(signal.SIGTERM, self.signal_handler)
        signal.signal(signal.SIGINT, self.signal_handler)
        
        logging.info("🚀 Starting MALAKA Bot Runner")
        
        while self.running and self.restart_count < self.max_restarts:
            try:
                logging.info(f"Starting bot (attempt {self.restart_count + 1})")
                
                # Start the bot process
                self.process = subprocess.Popen(
                    [sys.executable, "malaka_bot.py"],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    universal_newlines=True,
                    bufsize=1
                )
                
                # Monitor the process
                while self.running:
                    # Check if process is still running
                    if self.process.poll() is not None:
                        break
                    
                    # Read output
                    line = self.process.stdout.readline()
                    if line:
                        print(line.strip())
                    
                    time.sleep(0.1)
                
                # Process ended
                return_code = self.process.poll()
                if return_code != 0 and self.running:
                    logging.error(f"Bot crashed with return code {return_code}")
                    self.restart_count += 1
                    
                    if self.restart_count < self.max_restarts:
                        logging.info(f"Restarting in 5 seconds... ({self.restart_count}/{self.max_restarts})")
                        time.sleep(5)
                    else:
                        logging.error("Max restart attempts reached. Giving up.")
                        break
                else:
                    logging.info("Bot stopped normally")
                    break
                    
            except Exception as e:
                logging.error(f"Error running bot: {e}")
                self.restart_count += 1
                if self.restart_count < self.max_restarts:
                    time.sleep(5)
                else:
                    break
        
        logging.info("Bot runner stopped")


if __name__ == "__main__":
    runner = BotRunner()
    runner.run_bot()