from rich import print
print("[italic orange4][LOADING] Remember, Asuka loves you![/italic orange4]")

import re
import signal
import threading
import sys

from modules.server import set_ai_event_callback, run_websocket_server
from modules.ai.llm import construct_prompt
from modules.ai import get_llm, get_tts
from modules.ui import run_gui, get_qapp, get_subtitles, get_window, get_ui_signals
from modules.settings import save_settings, load_settings, get_config
from modules.audio import play_tts
from modules.reactions import ReactionQueue

from PyQt5.QtCore import QTimer
from rich.markup import escape

# === CONFIGURATION ===
LLM = None
TTS = None
REACTIONS = ReactionQueue()

# === AI + VOICE ===
def clean_response(text):
    """Keep what a voice can say (yelling included), drop emojis, markdown and thinking"""
    text = re.sub(r"<think>.*?(</think>|$)", "", text, flags=re.DOTALL)
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"\s*—\s*", ", ", text).replace("–", "-").replace("…", "...")
    return re.sub(r"[^\w\s?!',.:;%\"-]|_", "", text).strip()

def query_ai(prompt):
    response = LLM.generate(prompt)

    if response == None:
        return None

    return clean_response(response)

def is_blank(response):
    # Also catches "Blank." and "BLANK!"
    return not response or re.sub(r"\W", "", response).lower() in ("", "blank")

def speak_text(text):
    audio_data = TTS.generate_speech(text)

    if audio_data == None:
        return

    # Use signals to safely update UI from any thread
    ui_signals = get_ui_signals()
    ui_signals.show_subtitles.emit(text)
    ui_signals.change_to_talking.emit()

    # Wait for the line to finish so she never talks over herself
    try:
        play_tts(audio_data)
    finally:
        ui_signals.change_to_idle.emit()
        ui_signals.hide_subtitles.emit()

def react_to(event):
    prompt = construct_prompt(event)
    #print("[PROMPT]\n", prompt)
    response = query_ai(prompt)

    if is_blank(response):
        print("[AI] No response.")
        return

    print("[AI]:", response)
    speak_text(response)

def reaction_loop():
    while True:
        event = REACTIONS.get()
        try:
            react_to(event)
        except Exception as ex:
            # One failed line shouldn't shut her up for the rest of the session
            print(f"[red][AI] Failed to react: {escape(str(ex))}[/red]")


# === Main Program ===
def handle_exit(signal_received=None, frame=None):
    print("[red]Exiting...[red]")
    # save_settings()
    try:
        get_qapp().quit()  # gracefully close the Qt app
    except:
        pass
    sys.exit(0)

def main():
    global LLM, TTS
    set_ai_event_callback(REACTIONS.put)
    load_settings()
    conf = get_config()
    LLM = get_llm(conf.llm_service) # type: ignore
    TTS = get_tts(conf.tts_service) # type: ignore

# === START SERVER ===
if __name__ == "__main__":
    try:
        signal.signal(signal.SIGINT, handle_exit)
        main()
        threading.Thread(target=reaction_loop, daemon=True).start()
        threading.Thread(target=run_websocket_server, daemon=True).start()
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
