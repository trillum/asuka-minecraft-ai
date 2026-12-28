import json
import os
import time
from dataclasses import asdict, dataclass

from dotenv import load_dotenv
from rich import print

from modules import utils
from modules.types import BasePromptInfo, Settings

settings_file = "settings.json"
config: Settings = None


def get_config() -> Settings:
    return config


def load_settings():
    global config
    if config != None:
        return

    load_dotenv()

    if not os.path.exists(settings_file):
        config = Settings()
        save_settings()
        return

    with open(settings_file, "r", encoding="UTF-8") as f:
        data = json.load(f)
        utils.transform_env_values(data)
        config = Settings(**data)
        print("[orange1][SETTINGS] Settings loaded successfully[/orange1]")


def save_settings():
    with open(settings_file, "w", encoding="UTF-8") as f:
        json.dump(asdict(config), f, indent=4)
