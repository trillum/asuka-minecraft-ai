#!/usr/bin/env bash
set -euo pipefail

FILE="chatterbox.py"
URL="https://raw.githubusercontent.com/trillum/asuka-minecraft-ai/refs/heads/master/local-server/modules/ai/tts/remote-modules/chatterbox/chatterbox.py"

echo "Installing dependencies..."
pip install --upgrade chatterbox-tts fastapi uvicorn

if [ -f "$FILE" ]; then
    echo "$FILE already exists. Skipping download."
else
    echo "Downloading $FILE..."
    wget -O "$FILE" "$URL"
    echo "Download complete."
fi

echo "Starting FastAPI server..."
uvicorn chatterbox:app --host 0.0.0.0 --port 8190