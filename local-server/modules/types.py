from typing import TypedDict
from dataclasses import dataclass, field

class BasePromptInfo(TypedDict):
    day: str
    current_action: str
    player_state: str
    memory_context: str
    
@dataclass
class Settings:
    port: int = 5000
    llm_service: str = "openai"
    tts_service: str = "elevenlabs"
    system_prompt: str = "You are a witty, sassy, sarcastic AI companion observing a Minecraft player."
    
    generic: dict[str, object] = field(default_factory=lambda: {
        "temperature": 0.8,
        "max_tokens": 15000
    })

    llm: dict[str, dict[str, object]] = field(default_factory=lambda: {
        "ollama": {
            "HOST": "http://localhost:11434",
            "HEADERS": {'x-some-header': 'some-value'},
            "MODEL_ID": "",
        },
        "openai": {
            "API_KEY": "",
            "MODEL_ID": "gpt-5.4-nano"
        }
    })

    tts: dict[str, dict[str, object]] = field(default_factory=lambda: {
        "elevenlabs": {
            "API_KEY": "",
            "VOICE_ID": "",
            "MODEL_ID": "eleven_turbo_v2"
        },
        "chatterbox": {
            "exaggeration": 0.7,
            "temperature": 0.8,
            "audio_prompt_path": "input.wav"
        },
        "remote": {
            "BASE_URL": ""
        }
    })
    
