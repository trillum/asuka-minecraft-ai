import io
import os

import requests

from modules.ai.tts import BaseTTS

class ElevenlabsTTS(BaseTTS):
    def __init__(self):
        super().__init__()
        self.ELEVENLABS_API_KEY = str(os.getenv("ELEVENLABS_API_KEY"))
        self.VOICE_ID = "yj30vwTGJxSHezdAGsv9"


    def generate_speech(self, text):
        url = f"https://api.elevenlabs.io/v1/text-to-speech/{self.VOICE_ID}"
        headers = {
            "xi-api-key": self.ELEVENLABS_API_KEY,
            "Content-Type": "application/json"
        }
        payload = {
            "text": text,
            "model_id": "eleven_turbo_v2",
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
        return super().generate_speech()
