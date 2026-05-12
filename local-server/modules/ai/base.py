from modules.utils import safe_cast_bool
from enum import Enum
from typing import TypeVar
from rich import print

T = TypeVar("T")

class BaseAI:
    def __init__(self):
        pass

LLM_REGISTRY: dict[str, BaseAI] = {}
TTS_REGISTRY: dict[str, BaseAI] = {}
# STT_REGISTRY: dict[str, BaseAI] = {}

class AIType(Enum):
    LLM = "LLM"
    TTS = "TTS"
    # STT = "STT"

def register(service_name: str, service_class: type[T], type: AIType):
    try:
        if not issubclass(service_class, BaseAI):
            print(f"[bold red][REGISTRY] Failed to register class: {service_name}[/bold red]")
            return
    except TypeError:
        print(f"[bold red][REGISTRY] Failed to register class: {service_name}[/bold red]")
        return
    
    match type:
        case AIType.LLM:
            LLM_REGISTRY[service_name] = service_class
        case AIType.TTS:
            TTS_REGISTRY[service_name] = service_class
        # case AIType.STT:
        #     STT_REGISTRY[service_name] = service_class
        
    print(f"[orange1][REGISTRY] Registered {service_name} as {type.name}.[/orange1]")
