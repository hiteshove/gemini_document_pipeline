import json
import os
from datetime import datetime

OUTPUT_DIR = "output_json"
LOG_FILE = "pipeline.log"

os.makedirs(OUTPUT_DIR, exist_ok=True)

def save_json(data, filename: str):
    """Save JSON data to the output directory."""
    path = os.path.join(OUTPUT_DIR, filename)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def log_message(message: str):
    """Log messages with timestamps to both console and log file."""
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    full_message = f"[{timestamp}] {message}"
    print(full_message)
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(full_message + "\n")
