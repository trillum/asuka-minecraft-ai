import json

from modules.ai.llm import ollama, openai
from modules.ai.tts import elevenlabs

settings_file = "settings.conf"
config: dict[str, object] | None = None

llm_mapping = {
    "ollama": ollama,
    "openai": openai
}

tts_mapping = {
    "elevenlabs": elevenlabs,
}

def load_settings():
    if config != None: # type: ignore
        return
    with open(settings_file, "r", encoding="UTF-8") as f:
        config = json.load(f)

def save_settings():
    with open(settings_file, "r", encoding="UTF-8") as f:
        data = json.dump(config, f)
