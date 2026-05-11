import re
import signal
import threading
import sys
import time

from dotenv import load_dotenv
from modules.server import process_ai_reaction_callback
from modules.ai.llm import construct_prompt
from modules.ai import get_llm, get_tts
from modules.ui import run_gui, window, qapp
from modules.server import run_http_server
from modules.memory import memory, event_log
from modules.settings import save_settings, load_settings, config
from modules.audio import play_tts

load_dotenv()

# === CONFIGURATION ===
PROCESSING = False
LLM = None
TTS = None

# === AI + VOICE ===
def query_ai(prompt):
    response = LLM.generate(prompt)
    
    if response == None:
        return None
    
    return re.sub(r"[^a-zA-Z0-9\s\?',\.]", '', response)

def speak_text(text):
    audio_data = TTS.generate_speech(text)
    
    if audio_data == None:
        return
    
    window.change_to_talking()
    play_tts(audio_data)
    window.change_to_idle() 

def process_ai_reaction(latest_event):
    global PROCESSING
    if PROCESSING:
        return  # Prevent concurrent processing
    PROCESSING = True
    prompt = construct_prompt(latest_event)
    print("[PROMPT]\n", prompt)
    response = query_ai(prompt)

    if response == None or response.lower() == "blank":
        PROCESSING = False
        print("[AI] No response.")
        return

    print("[AI RESPONSE]:", response)
    speak_text(response)
    PROCESSING = False



# === Main Program === 
def handle_exit(signal_received, frame):
    print("Exiting...")
    save_settings()
    try:
        qapp.quit()  # gracefully close the Qt app
    except:
        pass
    sys.exit(0)

def main():
    global process_ai_reaction_callback, LLM, TTS
    process_ai_reaction_callback = process_ai_reaction
    try:
        load_settings()
        LLM = get_llm(config.llm_service) # type: ignore
        TTS = get_tts(config.tts_service) # type: ignore
    except Exception as ex:
        print(ex) 

# === START SERVER ===
if __name__ == "__main__":
    try:
        signal.signal(signal.SIGINT, handle_exit)
        main()
        threading.Thread(target=run_http_server, daemon=True).start()
        run_gui()
    except KeyboardInterrupt:
        print("\nCtrl+C received.")
        handle_exit()
