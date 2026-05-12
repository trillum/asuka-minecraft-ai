import io
import os

import requests

from modules.ai.tts import BaseTTS
from modules.ai import AIType, register

class ElevenlabsTTS(BaseTTS):
    def __init__(self):
        super().__init__()
        self.tts_config = self.tts_config.get("elevenlabs")
        
        self.API_KEY = self.tts_config.get("API_KEY")
        self.VOICE_ID = self.tts_config.get("VOICE_ID") # "yj30vwTGJxSHezdAGsv9"
        self.MODEL_ID = self.tts_config.get("MODEL_ID")
        
    def generate_speech(self, text):
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.VOICE_ID}?output_format=mp3_44100_128"
        headers = {
            "xi-api-key": self.API_KEY,
            "Content-Type": "application/json"
        }
        payload = {
            "text": text,
            "model_id": self.MODEL_ID,
            "voice_settings": {
                "stability": 0.6,
                "similarity_boost": 0.7
            }
        }

        response = requests.post(url, json=payload, headers=headers)

        if response.status_code == 200:
            return io.BytesIO(response.content)
        else:
            print("[TTS ERROR]", response.status_code, response.text)
        return super().generate_speech(text)

register(
    "elevenlabs",
    ElevenlabsTTS,
    AIType.TTS
)