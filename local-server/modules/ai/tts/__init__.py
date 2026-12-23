import io

from modules.settings import get_config
from modules.ai.base import BaseAI, TTS_REGISTRY


class BaseTTS(BaseAI):
    def __init__(self):
        self.tts_config = get_config().tts
        pass

    def generate_speech(self, text):
        return None

