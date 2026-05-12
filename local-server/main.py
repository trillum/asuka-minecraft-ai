from rich import print
print("[italic orange4][LOADING] Remember, Asuka loves you![/italic orange4]")

import re
import signal
import threading
import sys

from modules.server import set_ai_event_callback
from modules.ai.llm import construct_prompt
from modules.ai import get_llm, get_tts
from modules.ui import run_gui, get_qapp, get_subtitles, get_window, get_ui_signals
from modules.server import run_http_server
from modules.settings import save_settings, load_settings, get_config
from modules.audio import play_tts

from PyQt5.QtCore import QTimer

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

    # Use signals to safely update UI from any thread
    ui_signals = get_ui_signals()
    ui_signals.show_subtitles.emit(text)
    ui_signals.change_to_talking.emit()
    
    def play_and_cleanup():
        play_tts(audio_data)
        # Use signals to safely update UI from the thread
        ui_signals.change_to_idle.emit()
        ui_signals.hide_subtitles.emit()
    
    threading.Thread(target=play_and_cleanup, daemon=True).start()

def process_ai_reaction(latest_event):
    global PROCESSING
    if PROCESSING:
        return  # Prevent concurrent processing
    PROCESSING = True
    prompt = construct_prompt(latest_event)
    #print("[PROMPT]\n", prompt)
    response = query_ai(prompt)

    if response == None or response.lower() == "blank":
        PROCESSING = False
        print("[AI] No response.")
        return

    print("[AI]:", response)
    speak_text(response)
    PROCESSING = False


# === Main Program ===
def handle_exit(signal_received, frame):
    print("[red]Exiting...[red]")
    # save_settings()
    try:
        get_qapp().quit()  # gracefully close the Qt app
    except:
        pass
    sys.exit(0)

def main():
    global LLM, TTS
    set_ai_event_callback(process_ai_reaction)
    load_settings()
    conf = get_config()
    LLM = get_llm(conf.llm_service) # type: ignore
    TTS = get_tts(conf.tts_service) # type: ignore

# === START SERVER ===
if __name__ == "__main__":
    try:
        signal.signal(signal.SIGINT, handle_exit)
        main()
        threading.Thread(target=run_http_server, daemon=True).start()
        print("[bold green]Ready![/bold green]")
        run_gui()
    except KeyboardInterrupt:
        print("\nCtrl+C received.")
        handle_exit()
    except Exception as ex:
        import traceback
        print(f"[bold red][ERROR] {ex}[/bold red]")
        print(f"[bold red]{traceback.format_exc()}[/bold red]")
        sys.exit(1)