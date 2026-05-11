import io
from pydub import AudioSegment
from pydub.playback import play

def play_tts(audio_bytes: io.BytesIO):
    audio_bytes.seek(0)
    sound = AudioSegment.from_file(audio_bytes)
    play(sound)