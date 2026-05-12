from modules.ai.llm import BaseLLM
from modules.ai.base import register, AIType

class MockAILLM(BaseLLM):
    def __init__(self):
        super().__init__()
        
    def generate(self, prompt):
        # print("PROMPT:", prompt)
        return "Hello, my name is Asuka!"


register(
    "mockai",
    MockAILLM,
    AIType.LLM
)