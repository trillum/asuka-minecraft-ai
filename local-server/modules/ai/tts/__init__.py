from modules.settings import config

class BaseTTS:
    def __init__(self):
        self.llm_config = config.get("llm")
        pass

    def generate_speech(self, text):
        return None
