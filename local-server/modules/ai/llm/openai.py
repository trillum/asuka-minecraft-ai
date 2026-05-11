import os

from openai import OpenAI

from modules.ai.llm import BaseLLM

class OpenAILLM(BaseLLM):
    def __init__(self):
        super().__init__()

        self.client = OpenAI(
            api_key=os.getenv("OPENAI_APIKEY"),
        )

        self.model_id = self.l

    def generate(self, prompt):
        response = self.client.chat.completions.create(
            model=self.llm_config["model_id"],
            messages=[
                {"role": "system", "content": "You are a witty, sassy, sarcastic AI companion observing a Minecraft player."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=15000,
            temperature=0.8
        )

        return super().generate()
