import os

from modules.ai.llm import BaseLLM
from modules.ai import register, AIType
from modules.settings import get_config
from modules.utils import safe_cast, safe_convert
from modules.memory import messages, add_message

class OpenAILLM(BaseLLM):
    def __init__(self):
        super().__init__()
        from openai import OpenAI
        
        self.llm_config = self.llm_config.get("openai")
        
        generic = get_config().generic
        self.MAX_TOKENS = generic.get("max_tokens", 0)
        self.TEMPERATURE = generic.get("temperature", 0.8)
        
        self.MODEL_ID = self.llm_config.get("MODEL_ID", "")
        self.API_KEY = self.llm_config.get("API_KEY", "")
        
        self.client = OpenAI(
            api_key=self.API_KEY,
        )

    def generate(self, prompt):
        add_message("user", prompt)
        
        response = self.client.chat.completions.create(
            model=self.MODEL_ID,
            messages=messages,
            max_completion_tokens=self.MAX_TOKENS,
            temperature=self.TEMPERATURE
        )
        
        response = safe_cast(response.choices[0].message.content, str).strip()
        
        if response:
            add_message("assistant", response)
            return response

        return super().generate(prompt)

register(
    "openai",
    OpenAILLM,
    AIType.LLM
)