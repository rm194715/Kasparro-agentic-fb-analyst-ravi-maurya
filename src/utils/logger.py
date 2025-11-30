# src/utils/logger.py

import datetime

def log_event(message: str):
    """
    Simple timestamped logger for tracking agent events.
    """
    timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    print(f"[{timestamp}] {message}")

