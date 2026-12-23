import io
import os

import requests

from modules.ai.tts import BaseTTS
from modules.ai import AIType, register

class ElevenlabsTTS(BaseTTS):
    def __init__(self):
        super().__init__()
        self.tts_config = self.tts_config.get("elevenlabs")
        
        self.API_KEY = self.tts_config.get("API_KEY").strip()
        self.VOICE_ID = self.tts_config.get("VOICE_ID").strip() # "yj30vwTGJxSHezdAGsv9"
        self.MODEL_ID = self.tts_config.get("MODEL_ID").strip()
        
    def generate_speech(self, text):
        try:
            url = f"https://api.us.elevenlabs.io/v1/text-to-speech/{self.VOICE_ID}?output_format=wav_48000"
            headers = {
                "xi-api-key": self.API_KEY,
                "Content-Type": "application/json",
                "Accept": "audio/mpeg"
            }
            payload = {
                "text": text,
                "model_id": self.MODEL_ID,
                "voice_settings": {
                    "stability": 0.6,
                    "similarity_boost": 0.7
                }
            }

            response = requests.post(url, json=payload, headers=headers, timeout=8)

            if response.status_code == 200:
                print("[TTS] Success")
                return io.BytesIO(response.content)
            else:
                print("[TTS ERROR]", response.status_code, response.text)
            
        except requests.exceptions.Timeout:
            print("Request timed out")
        except requests.exceptions.RequestException as e:
            print("Request failed:", e)
            
        return super().generate_speech(text)

register(
    "elevenlabs",
    ElevenlabsTTS,
    AIType.TTS
)