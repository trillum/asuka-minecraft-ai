from modules.ai.base import LLM_REGISTRY, TTS_REGISTRY, register, AIType#, STT_REGISTRY

def get_llm(service_name):
    cls = LLM_REGISTRY.get(service_name)
    if cls is None:
        raise ValueError(f"LLM service '{service_name}' not found. Available: {list(LLM_REGISTRY.keys())}")
    return cls()

def get_tts(service_name):
    cls = TTS_REGISTRY.get(service_name)
    if cls is None:
        raise ValueError(f"TTS service '{service_name}' not found. Available: {list(TTS_REGISTRY.keys())}")
    return cls()

# Import all LLM and TTS implementations at the END to trigger registration
# This avoids circular import issues
from modules.ai.llm import openai, ollama, mockai
from modules.ai.tts import elevenlabs, chatterbox

# def get_stt(service_name) -> BaseTTS:
#     pass