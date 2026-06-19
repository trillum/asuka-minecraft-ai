#!/usr/bin/env python3
"""
coqui_tts_player.py

Minimal wrapper for Coqui TTS + pygame.mixer playback.

Requirements:
    pip install TTS pygame numpy scipy

Usage:
    python coqui_tts_player.py
"""
import io
import wave
import tempfile
import threading
import os
from typing import Optional, Tuple

import numpy as np
from scipy.io import wavfile

from TTS.api import TTS
import pygame


class CoquiTTSPlayer:
    """
    Wrapper for Coqui TTS that synthesizes text and plays it using pygame.mixer.
    - talk(text, blocking=True): synthesize + play
    - stop(): stop playback
    - close(): stop and clean up resources
    """

    def __init__(self, model_name: Optional[str] = None, device: str = "cpu"):
        """
        model_name: Coqui TTS model identifier (None uses default auto model)
        device: "cpu" or "cuda"
        """
        self.model_name = model_name
        self.device = device
        self.tts: Optional[TTS] = None
        self._mixer_initialized = False
        self._play_lock = threading.Lock()
        # Used if fallback writes a temp file
        self._tempfile_path: Optional[str] = None

    def _ensure_model(self):
        if self.tts is None:
            # progress_bar False avoids noisy output
            self.tts = TTS(model_name=self.model_name, progress_bar=False, gpu=(self.device != "cpu"))

    def _init_mixer(self, sample_rate: int, channels: int):
        # If mixer already init, we don't re-init. Some apps may want re-init with new rate,
        # but pygame typically resamples.
        if not self._mixer_initialized:
            pygame.mixer.init(frequency=sample_rate, size=-16, channels=channels)
            self._mixer_initialized = True

    def _prepare_audio(self, audio: np.ndarray) -> Tuple[np.ndarray, int]:
        """
        Normalize / ensure numpy array format.
        Returns (int16_array, channels)
        """
        # If audio is float in -1..1 convert to int16
        if audio.dtype.kind == "f":
            audio = np.clip(audio, -1.0, 1.0)
            int16 = (audio * 32767.0).astype(np.int16)
        elif audio.dtype == np.int16:
            int16 = audio
        else:
            # generic fallback
            int16 = (audio.astype(np.float32) * 32767.0).astype(np.int16)
        return int16

    def _audio_to_wav_bytes(self, int16_audio: np.ndarray, sr: int) -> bytes:
        """
        Build a WAV file in memory and return bytes.
        Accepts int16 numpy array. Supports mono (n,) or interleaved stereo (n,2).
        """
        if int16_audio.ndim == 1:
            nchannels = 1
            frames = int16_audio.tobytes()
        elif int16_audio.ndim == 2:
            nchannels = int16_audio.shape[1]
            frames = int16_audio.flatten().tobytes()
        else:
            # flatten any higher dims
            int16_audio = int16_audio.reshape(-1)
            nchannels = 1
            frames = int16_audio.tobytes()

        buf = io.BytesIO()
        with wave.open(buf, "wb") as wf:
            wf.setnchannels(nchannels)
            wf.setsampwidth(2)  # 16-bit
            wf.setframerate(sr)
            wf.writeframes(frames)
        return buf.getvalue()

    def _play_bytes_with_pygame(self, wav_bytes: bytes, sr: int, channels: int, blocking: bool):
        """
        Try to play from an in-memory buffer. If pygame rejects the buffer,
        raise pygame.error so caller can fallback to a temp file.
        """
        # init mixer matching produced audio if not already
        if not self._mixer_initialized:
            pygame.mixer.init(frequency=sr, size=-16, channels=channels)
            self._mixer_initialized = True

        buf = io.BytesIO(wav_bytes)
        buf.seek(0)

        def _play():
            with self._play_lock:
                # stop current playback first
                try:
                    if pygame.mixer.get_init() is None:
                        # re-init fallback
                        pygame.mixer.init(frequency=sr, size=-16, channels=channels)
                except Exception:
                    pass

                if pygame.mixer.get_busy():
                    pygame.mixer.music.stop()

                # pygame accepts file-like object only on some builds.
                # This call may raise pygame.error if unsupported.
                pygame.mixer.music.load(buf)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)

        if blocking:
            _play()
        else:
            t = threading.Thread(target=_play, daemon=True)
            t.start()

    def _play_wavfile_with_pygame(self, path: str, sr: int, channels: int, blocking: bool):
        """Play from a real WAV file on disk using pygame."""
        if not self._mixer_initialized:
            pygame.mixer.init(frequency=sr, size=-16, channels=channels)
            self._mixer_initialized = True

        def _play():
            with self._play_lock:
                if pygame.mixer.get_busy():
                    pygame.mixer.music.stop()
                pygame.mixer.music.load(path)
                pygame.mixer.music.play()
                while pygame.mixer.music.get_busy():
                    pygame.time.wait(100)

        if blocking:
            _play()
        else:
            t = threading.Thread(target=_play, daemon=True)
            t.start()

    def talk(self, text: str, blocking: bool = True):
        """
        Synthesize `text` and play it.
        - blocking: if True, returns after playback finishes.
        """

        if not text:
            raise ValueError("text must be a non-empty string")

        self._ensure_model()

        # Try to get numpy audio + sr from the TTS object.
        try:
            # Many TTS models return (waveform, sample_rate)
            audio_output = self.tts.tts(text)
            # If API returns two-tuple: (audio, sr)
            if isinstance(audio_output, tuple) and len(audio_output) == 2:
                audio, sr = audio_output
            else:
                # Some versions return array only or behave differently
                # Fallback: write to temp file via tts_to_file
                raise TypeError("unexpected tts return, falling back to file")
        except Exception:
            # Use tts_to_file fallback and read it back
            tmpf = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
            tmp_name = tmpf.name
            tmpf.close()
            try:
                self.tts.tts_to_file(text=text, file_path=tmp_name)
                sr, int16 = wavfile.read(tmp_name)
                # convert to float32 range -1..1 then back to int16 for consistent handling
                if int16.dtype == np.int16:
                    audio = int16.astype(np.float32) / 32767.0
                    audio = (audio * 32767.0).astype(np.int16)
                else:
                    audio = int16
            finally:
                # leave cleanup to later or remove immediately
                try:
                    os.unlink(tmp_name)
                except Exception:
                    pass
            # set sr from read file (already set)
        # At this point we expect `audio` and `sr` to exist
        if isinstance(audio, np.ndarray):
            int16_audio = self._prepare_audio(audio)
        else:
            # in case audio is list
            int16_audio = self._prepare_audio(np.array(audio))

        # Determine channels for mixer init
        if int16_audio.ndim == 1:
            channels = 1
        else:
            channels = int16_audio.shape[1]

        # Try in-memory playback first
        try:
            wav_bytes = self._audio_to_wav_bytes(int16_audio, sr)
            self._play_bytes_with_pygame(wav_bytes, sr, channels, blocking=blocking)
        except Exception as e:
            # If in-memory fails (pygame may not accept file-like), fallback to temp file
            try:
                tf = tempfile.NamedTemporaryFile(suffix=".wav", delete=False)
                tf_name = tf.name
                tf.close()
                wavfile.write(tf_name, sr, int16_audio)
                # keep path to allow cleanup later
                self._tempfile_path = tf_name
                self._play_wavfile_with_pygame(tf_name, sr, channels, blocking=blocking)
            finally:
                # cleanup file after non-blocking playback finishes or immediately after blocking playback
                if blocking and self._tempfile_path:
                    try:
                        os.unlink(self._tempfile_path)
                    except Exception:
                        pass
                    self._tempfile_path = None

    def stop(self):
        """Stop playback."""
        try:
            if pygame.mixer.get_init() is not None:
                pygame.mixer.music.stop()
        except Exception:
            pass

    def close(self):
        """Stop and free mixer and model."""
        self.stop()
        try:
            if self._mixer_initialized:
                pygame.mixer.quit()
                self._mixer_initialized = False
        except Exception:
            pass
        # remove leftover temp file if any
        if self._tempfile_path and os.path.exists(self._tempfile_path):
            try:
                os.unlink(self._tempfile_path)
            except Exception:
                pass
            self._tempfile_path = None
        # unload model
        self.tts = None


if __name__ == "__main__":
    # small demo
    player = CoquiTTSPlayer(model_name=None, device="cpu")
    try:
        print("Synthesizing and playing: 'Hello from Coqui TTS.'")
        player.talk("Hello from Coqui TTS.", blocking=True)
        print("Done.")
    finally:
        player.close()