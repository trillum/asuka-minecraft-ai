# Asuka Minecraft AI

A Minecraft AI system with a local server, mod support, and optional remote TTS modules.

---

## 🚀 Local Server Setup

You have three ways to run the local server.

### Option 1 — Clone and run

```bash
git clone https://github.com/trillum/asuka-minecraft-ai
cd asuka-minecraft-ai/local-server
python main.py
```

### Option 2 — Prebuilt binary

Download the latest release:

[https://github.com/trillum/asuka-minecraft-ai/releases](https://github.com/trillum/asuka-minecraft-ai/releases)

---

## 🧩 Minecraft Mod Setup

You also have three ways to install the mod.

### Option 1 — Clone and build

```bash
git clone https://github.com/trillum/asuka-minecraft-ai
cd mod
```

Open it in your Java IDE (IntelliJ recommended) and build the project.

### Option 2 — Prebuilt mod

Download the compiled JAR from:

[https://github.com/trillum/asuka-minecraft-ai/releases](https://github.com/trillum/asuka-minecraft-ai/releases)

---

## 🎙 Remote TTS Modules

To use remote text-to-speech servers:

1. Browse available modules:

[https://github.com/trillum/asuka-minecraft-ai/tree/master/local-server/modules/ai/tts/remote-modules](https://github.com/trillum/asuka-minecraft-ai/tree/master/local-server/modules/ai/tts/remote-modules)

2. Pick a module folder

3. Download and run its `start.sh` on your remote machine:

```bash
bash start.sh
```

4. Add the IP from the remote machine and put it into the settings.json
```json
"remote": {
    "BASE_URL": "http://YOURIP:PORT/"
}
```

Make sure the server has:

* Python installed with torch
* Required dependencies from the module (it should also self install dependencies)

---

## 🛠 Contributing

Feel free to contribute.

A few basic rules:

* Don’t break anything, got it?
* Test (or else)

Have fun building.
