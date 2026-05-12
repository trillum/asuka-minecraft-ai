import json
import time
import os

from dataclasses import dataclass, asdict
from modules.types import BasePromptInfo, Settings
from rich import print

settings_file = "settings.json"
config: Settings = None

def get_config() -> Settings:
    return config

def load_settings(): 
    global config
    if config != None:
        return
    
    if not os.path.exists(settings_file):
        config = Settings()
        save_settings()
        return
    
    with open(settings_file, "r", encoding="UTF-8") as f:
        data = json.load(f)
        config = Settings(**data)
        print("[orange1][SETTINGS] Settings loaded successfully[/orange1]")

def save_settings():
    with open(settings_file, "w", encoding="UTF-8") as f:
        json.dump(asdict(config), f, indent=4)

