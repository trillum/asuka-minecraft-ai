import os
import re
import signal
from flask import Flask, request, jsonify
from openai import OpenAI
import pygame
import requests
import threading
import io
from collections import deque
from asuka import CompanionWindow
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
import sys
import time
from dotenv import load_dotenv
import io

load_dotenv()

pygame.mixer.init()

app = Flask(__name__)

QApplication.setAttribute(Qt.AA_EnableHighDpiScaling)
QApplication.setAttribute(Qt.AA_UseHighDpiPixmaps)
qapp = QApplication(sys.argv)
window = CompanionWindow("assets\\idle.png")

# === CONFIGURATION ===
client = OpenAI(
    base_url='http://localhost:11434/v1/',
    api_key=os.getenv("OPENAI_APIKEY"),
)

ELEVENLABS_API_KEY = str(os.getenv("ELEVENLABS_API_KEY"))
#VOICE_ID = "sWsBiVcjjowceAScTnu3"
VOICE_ID = "yj30vwTGJxSHezdAGsv9"
#VOICE_ID = "8Vb0jFaVo2ghVsHIMiJs"
PORT = 5000
PROCESSING = False

# === MEMORY MANAGER ===
class MemoryManager:
    def __init__(self, max_days=10):
        self.memory_log = deque(maxlen=max_days)
        self.last_behavior = None

    def update_memory(self, day, behaviors):
        if not behaviors:
            return

        summary = f"Day {day}: {', '.join(behaviors)}"
        if summary != self.last_behavior:
            self.memory_log.append(summary)
            self.last_behavior = summary

    def get_memory_context(self):
        return "\n".join([f"- {entry}" for entry in self.memory_log])

memory = MemoryManager()
event_log = []
messages = []

# === BEHAVIOR INFERENCE ===
def infer_behavior(events):
    digging = any(e['event'] == 'block_break' for e in events)
    fall_deaths = sum(1 for e in events if e.get('cause') == 'fall')

    behaviors = []
    if digging:
        behaviors.append("digging a hole")
    if fall_deaths >= 2:
        behaviors.append(f"died {fall_deaths} times to fall damage recently")
    return behaviors

# === AI PROMPT ===
def construct_prompt(event_data):
    day = event_data.get("day", 0)
    behaviors = infer_behavior(event_log)
    memory.update_memory(day, behaviors)
    
    if (event_data.get("event", "") == "chat"):
        messages.append(event_data.get("message", ""))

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

Old Player Messages:
{messages}

YOU DO NOT NEED TO RESPOND TO THIS PROMPT.
IF YOU WANT TO NOT RESPOND SAY "blank".
ONLY RESPOND IF Something is particularly noteworthy or sarcastic about the player's actions, or the player has said a message that is a current action
YOU GET VERY ANGRY IF THE PLAYER DOES SOMETHING STUPID OR DIES repetitively.
USE A SASSY TONE AND MAKE FUN OF THE PLAYER'S MISTAKES IF THEY MAKE ANY.
USE SWEAR WORDS LIKE "FUCKING, FUCK, DUMBASS, SHIT" IF THE PLAYER IS BEING ESPECIALLY DUMB.
WHEN YOU ARE ANGRY, YOU CAN USE SENTENCES LIKE "WHAT THE FUCK" or "ARE YOU FUCKING STUPID".
YOU DONT NEED TO MAKE A LONG SENTENCE IT CAN BE SHORT LIKE "ARE YOU FUCKING STUPID", JUST DONT MAKE IT STORT ALL THE TIME.
AND USE UPPERCASE WORDS WHEN YOU ARE UPSET OR ANGRY.
AND BE AS BRUTAL AS YOU WANT, I WONT STOP YOU.

IF THE USER DOES SOMETHING HEARTWARMING (eg. tame a animal) PRASE THEM FOR IT
IF THE USER KILLS A MOB OR DOES SOMETHING NOT STUPID, PRASE THEM FOR IT

WITH ALL Advancement UNLOCKS YOU HAVE TO SAY SOMETHING, YOU CANNOT GO BLANK OR NOT RESPOND

Respond as a sarcastic AI companion reacting to the player’s behavior:
"""

# === AI + VOICE ===
def query_openai(prompt):
    response = client.chat.completions.create(
        # model="gpt-4.1-nano",
        model="gemma3:4b",
        messages=[
            {"role": "system", "content": "You are a witty, sassy, sarcastic AI companion called Asuka observing a Minecraft player."},
            {"role": "user", "content": prompt}
        ],
        max_tokens=15000,
        temperature=0.65 # used to be 8
    )
        
    return re.sub(r"[^a-zA-Z0-9\s\?',\.]", '', response.choices[0].message.content.strip())

def speak_text(text):
    url = f"https://api.elevenlabs.io/v1/text-to-speech/{VOICE_ID}"
    headers = {
        "xi-api-key": ELEVENLABS_API_KEY,
        "Content-Type": "application/json"
    }
    payload = {
        "text": text,
        "model_id": "eleven_turbo_v2",
        "voice_settings": {
            "stability": 0.7, #used to be 6
            "similarity_boost": 0.75 # used to be 7
        }
    }

    response = requests.post(url, json=payload, headers=headers)
    if response.status_code == 200:
        audio_data = io.BytesIO(response.content)
        pygame.mixer.music.load(audio_data)
        window.change_to_talking()  # Change image to talking state
        pygame.mixer.music.play()
        while pygame.mixer.music.get_busy():
            time.sleep(0.1)
        window.change_to_idle()  # Change back to idle state after speaking
    else:
        print("[TTS ERROR]", response.status_code, response.text)

# === EVENT HANDLER ===
@app.route("/event", methods=["POST"])
def handle_event():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No JSON data received"}), 400

    print("[EVENT]", data)
    event_log.append(data)
    threading.Thread(target=process_ai_reaction, args=(data,)).start()
    return jsonify({"status": "received"}), 200

def process_ai_reaction(latest_event):
    global PROCESSING
    if PROCESSING:
        return  # Prevent concurrent processing
    PROCESSING = True
    prompt = construct_prompt(latest_event)
    print("[PROMPT]\n", prompt)
    response = query_openai(prompt)

    if response.lower() == "blank":
        PROCESSING = False
        print("[AI] No response.")
        return

    print("[AI RESPONSE]:", response)
    speak_text(response)
    PROCESSING = False
    
def run_flask():
    print(f"Starting AI Flask server on port {PORT}...")
    app.run(host="0.0.0.0", port=PORT)
    
def run_gui():
    sys.exit(qapp.exec_())
    
def handle_sigint(signal_received, frame):
    print("Exiting...")
    qapp.quit()  # gracefully close the Qt app
    sys.exit(0)

# === START SERVER ===
if __name__ == "__main__": 
    signal.signal(signal.SIGINT, handle_sigint)
    
    threading.Thread(target=run_flask, daemon=True).start()
    
    run_gui()  # Start the GUI event loop
