from modules.settings import config

class BaseLLM:
    def __init__(self):
        self.llm_config = config.get("llm")
        pass

    def generate(self, prompt):
        return None
