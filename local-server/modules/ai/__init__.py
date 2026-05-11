from modules.ai.base import BaseAI, AIType, LLM_REGISTRY, TTS_REGISTRY, STT_REGISTRY, register

def get_llm(service_name):
    cls = LLM_REGISTRY.get(service_name)
    return cls()

def get_tts(service_name):
    cls = TTS_REGISTRY.get(service_name)
    return cls()

# def get_stt(service_name) -> BaseTTS:
#     pass