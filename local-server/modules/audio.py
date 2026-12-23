import io
import os
import tempfile
import wave
import simpleaudio as sa

def play_tts(audio_data):
    audio_data.seek(0)

    with wave.open(audio_data, "rb") as wav_file:
        audio = wav_file.readframes(wav_file.getnframes())
        sample_rate = wav_file.getframerate()
        channels = wav_file.getnchannels()
        sampwidth = wav_file.getsampwidth()

    play_obj = sa.play_buffer(audio, channels, sampwidth, sample_rate)
    play_obj.wait_done()