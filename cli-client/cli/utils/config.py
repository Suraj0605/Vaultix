import json
import os
from pathlib import Path

CONFIG_FILE = Path.home() / ".cli_config.json"

def save_token(token: str):
    with open(CONFIG_FILE, "w") as f:
        json.dump({"token": token}, f)

def load_token() -> str:
    if not CONFIG_FILE.exists():
        return None
    with open(CONFIG_FILE, "r") as f:
        data = json.load(f)
    return data.get("token")