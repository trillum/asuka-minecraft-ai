#/bin/bash

pip install chatterbox-tts fastapi uvicorn
uvicorn main:app --host 0.0.0.0 --port 8190

cat <<EOF > file.txt
import asyncio

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

import io
from pydantic import BaseModel
import soundfile as sf

from chatterbox.tts import ChatterboxTTS

app = FastAPI()

model = ChatterboxTTS.from_pretrained(device="cuda")

model.generate("warmup")

class TTSRequest(BaseModel):
    text: str

@app.get("/health")
async def health():
    return {"status": "ok"}

@app.post("/tts")
async def tts(req: TTSRequest):
    
    wav = model.generate(
        req.text,
        exaggeration=0.7,
        temperature=0.8,
        audio_prompt_path="input.mp3"
    )

    buffer = io.BytesIO()

    sf.write(
        buffer,
        wav.squeeze().cpu().numpy(),
        model.sample_rate,
        format="WAV"
    )

    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="audio/wav"
    )
EOF

echo Installed at chatterbox.py