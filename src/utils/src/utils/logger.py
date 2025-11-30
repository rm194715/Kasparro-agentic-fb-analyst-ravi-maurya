import json
import os
from datetime import datetime

LOG_DIR = "logs"
os.makedirs(LOG_DIR, exist_ok=True)

def _log_path():
    """Return file path for today's log file."""
    date_str = datetime.now().strftime("%Y-%m-%d")
    return os.path.join(LOG_DIR, f"log_{date_str}.jsonl")

def log_event(event_type: str, details: dict):
    """
    Write a structured JSON log entry.

    Args:
        event_type (str): Category of event (e.g., "planner", "insight", "evaluator").
        details (dict): Arbitrary data to log.
    """
    entry = {
        "timestamp": datetime.utcnow().isoformat(),
        "event_type": event_type,
        "details": details,
    }

    with open(_log_path(), "a") as f:
        f.write(json.dumps(entry) + "\n")

    # Also return entry in case caller wants to inspect
    return entry
