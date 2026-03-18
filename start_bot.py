"""
Bot startup script with proper process management
"""

import os
import sys
import subprocess
import time


def check_bot_running():
    """Check if bot is already running"""
    try:
        # Check for python processes running main.py
        result = subprocess.run(
            ["tasklist", "/FI", "IMAGENAME eq python.exe"],
            capture_output=True,
            text=True,
        )
        output = result.stdout.lower()

        # Count python processes
        python_count = output.count("python.exe")

        # If more than 1, there might be multiple instances
        if python_count > 1:
            print(f"Found {python_count} Python processes")
            return True
        return False
    except:
        return False


def kill_existing_bots():
    """Kill existing Python processes"""
    try:
        subprocess.run(
            ["taskkill", "/F", "/IM", "python.exe"], capture_output=True, check=False
        )
        subprocess.run(
            ["taskkill", "/F", "/IM", "pythonw.exe"], capture_output=True, check=False
        )
        time.sleep(3)
        print("Killed existing Python processes")
    except Exception as e:
        print(f"Warning: {e}")


def main():
    """Main startup"""
    print("Starting Computer Control Agent...")
    print("=" * 50)

    # Kill existing processes
    kill_existing_bots()

    # Wait for Telegram API to clear
    print("Waiting 10 seconds for Telegram API to clear...")
    time.sleep(10)

    # Check if still running
    if check_bot_running():
        print("Warning: Python processes still detected")
        response = input("Continue anyway? (y/n): ")
        if response.lower() != "y":
            return

    # Change to project directory
    os.chdir("C:\\Users\\ming6\\Coputer control")

    print("Starting bot...")
    print("Press Ctrl+C to stop")
    print("=" * 50)

    # Start bot using pythonw for no console window
    subprocess.Popen(["python", "main.py"], cwd="C:\\Users\\ming6\\Coputer control")

    print("Bot started!")
    time.sleep(2)

    # Check if running
    if check_bot_running():
        print("✓ Bot is running")
    else:
        print("✗ Bot failed to start")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nStartup cancelled")
