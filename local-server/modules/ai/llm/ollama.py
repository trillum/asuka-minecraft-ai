from modules.ai.llm import BaseLLM
from modules.ai import register, AIType
from modules.settings import get_config
from modules.memory import messages, add_message
from ollama import Client as OllamaClient

class OllamaLLM(BaseLLM):
    def __init__(self):
        self.llm_config = self.llm_config.get("ollama")
        
        generic = get_config().get("generic")
        self.MAX_TOKENS = generic.get("max_tokens", 0)
        self.TEMPERATURE = generic.get("temperature", 0.8)

        self.HOST = self.llm_config.get("HOST")
        self.HEADERS = self.llm_config.get("HEADERS")
        self.MODEL_ID = self.llm_config.get("MODEL_ID")
        
        self.client = OllamaClient(
            host=self.HOST,
            headers=self.HEADERS,
        )
        
        super().__init__()

    def generate(self, prompt):
        add_message("user", prompt)
        response = self.client.chat(model=self.MODEL_ID, messages=messages, options={
            "temperature": self.TEMPERATURE,
            "num_predict": self.MAX_TOKENS
        })
        
        response = response.message.content
        
        if response:
            add_message("assistant", response)
            return response
        
        return super().generate(prompt)

register(
    "ollama",
    OllamaLLM,
    AIType.LLM
)