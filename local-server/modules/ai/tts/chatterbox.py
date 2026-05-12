import io
import os

import requests
import soundfile as sf

from modules.ai.tts import BaseTTS
from modules.ai import AIType, register

class ChatterboxTTS(BaseTTS):
    def __init__(self):
        super().__init__()
        from chatterbox.tts_turbo import ChatterboxTurboTTS as ChatterboxModel
        self.tts_config = self.tts_config.get("chatterbox")
        self.model = ChatterboxModel.from_pretrained(device="cpu")
        
    def generate_speech(self, text):
        wav = self.model.generate(
            text,
            self.tts_config.get("exaggeration", 0.7),
            self.tts_config.get("temperature", 0.8)
        )  
        
        buffer = io.BytesIO()
        sf.write(buffer, wav.squeeze().cpu().numpy(), 24000, format="WAV")
        buffer.seek(0)
        
        return buffer

register(
    "chatterbox",
    ChatterboxTTS,
    AIType.TTS
)