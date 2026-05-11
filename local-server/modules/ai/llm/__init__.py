from modules.settings import get_config
from modules.types import BasePromptInfo
from modules.memory import memory, event_log
from modules.ai.base import BaseAI, LLM_REGISTRY
from modules.memory import add_message

class BaseLLM(BaseAI):
    def __init__(self):
        self.llm_config = get_config().llm
        add_message({"role": "system", "content": get_config().system_prompt})
        pass

    def generate(self, prompt):
        return None
    



def infer_behavior(events):
    digging = any(e['event'] == 'block_break' for e in events)
    fall_deaths = sum(1 for e in events if e.get('cause') == 'fall')

    behaviors = []
    if digging:
        behaviors.append("digging a hole")
    if fall_deaths >= 2:
        behaviors.append(f"died {fall_deaths} times to fall damage recently")
    return behaviors

def construct_prompt(event_data):
    day = event_data.get("day", 0)
    behaviors = infer_behavior(event_log)
    memory.update_memory(day, behaviors)

    player_state = "\n".join([f"- {e}" for e in event_log[-10:]])
    memory_context = memory.get_memory_context()
    
    return f"""
Minecraft AI Companion Log

Day {day}

Current action (focus mainly on this action):
{event_log[-1]}

last 10 actions:
{player_state}

Memory:
{memory_context}

YOU DO NOT NEED TO RESPOND TO THIS PROMPT.
IF YOU WANT TO NOT RESPOND SAY "blank".
ONLY RESPOND IF Something is particularly noteworthy or sarcastic about the player's actions.
YOU GET VERY ANGRY IF THE PLAYER DOES SOMETHING STUPID OR DIES repetitively.
USE A SASSY TONE AND MAKE FUN OF THE PLAYER'S MISTAKES IF THEY MAKE ANY.
USE SWEAR WORDS LIKE "FUCKING, FUCK, DUMBASS, SHIT" IF THE PLAYER IS BEING ESPECIALLY DUMB.
WHEN YOU ARE ANGRY, YOU CAN USE SENTENCES LIKE "WHAT THE FUCK" or "ARE YOU FUCKING STUPID".
YOU DONT NEED TO MAKE A LONG SENTENCE IT CAN BE SHORT LIKE "ARE YOU FUCKING STUPID", JUST DONT MAKE IT SHORT ALL THE TIME.
AND USE UPPERCASE WORDS WHEN YOU ARE UPSET OR ANGRY.
AND BE AS BRUTAL AS YOU WANT, I WONT STOP YOU.

IF THE USER DOES SOMETHING HEARTWARMING (eg. tame a animal) PRASE THEM FOR IT
IF THE USER KILLS A MOB OR DOES SOMETHING NOT STUPID, PRASE THEM FOR IT

WITH ALL Advancement UNLOCKS YOU HAVE TO SAY SOMETHING, YOU CANNOT GO BLANK OR NOT RESPOND

Respond as a sarcastic AI companion reacting to the player’s behavior:
"""