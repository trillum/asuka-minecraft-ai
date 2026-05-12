import io
import os

import requests

from modules.ai.tts import BaseTTS
from modules.ai import AIType, register

class RemoteTTS(BaseTTS):
    def __init__(self):
        super().__init__()
        self.tts_config = self.tts_config.get("remote")
        self.BASE_URL = self.tts_config.get("BASE_URL")
        
    def generate_speech(self, text):
        url = self.BASE_URL
        headers = {
            "Content-Type": "application/json"
        }
        payload = {
            "text": text,
        }

        response = requests.post(url, json=payload, headers=headers)

        if response.status_code == 200:
            return io.BytesIO(response.content)
        else:
            print("[TTS ERROR]", response.status_code, response.text)
        return super().generate_speech(text)

register(
    "remote",
    RemoteTTS,
    AIType.TTS
)