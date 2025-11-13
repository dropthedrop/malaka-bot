#!/usr/bin/env python3
"""
Simple test runner for local testing only
DO NOT USE IN PRODUCTION - will conflict with cloud instance
"""

import subprocess
import sys
import time

def run_test_bot():
    """Run test bot locally for debugging"""
    print("⚠️  WARNING: This is for LOCAL TESTING ONLY!")
    print("⚠️  Your production bot is running in the cloud.")
    print("⚠️  This will cause conflicts. Press Ctrl+C to stop anytime.\n")
    
    time.sleep(3)  # Give user time to read warning
    
    try:
        python_path = r"C:/Users/ALEKO/projects/malaka-bot/.venv/Scripts/python.exe"
        process = subprocess.run([python_path, "test_bot.py"], check=True)
    except KeyboardInterrupt:
        print("\n🛑 Test stopped by user")
    except subprocess.CalledProcessError as e:
        print(f"\n❌ Test bot failed: {e}")
    
if __name__ == "__main__":
    run_test_bot()