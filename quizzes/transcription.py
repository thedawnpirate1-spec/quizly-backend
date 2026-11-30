"""Cached local Whisper inference, serialized to bound concurrent model memory."""

from functools import lru_cache
from threading import Lock

from django.conf import settings

INFERENCE_LOCK = Lock()


@lru_cache(maxsize=1)
def load_model(name):
    """Import the optional heavy dependency only when transcription is requested."""
    import whisper

    return whisper.load_model(name, device="cpu")


def transcribe(audio):
    """Run one CPU transcription at a time using the shared model."""
    with INFERENCE_LOCK:
        result = load_model(settings.WHISPER_MODEL).transcribe(str(audio), fp16=False)
    text = result["text"].strip()
    if not text:
        raise ValueError("No speech could be transcribed from the video.")
    return text
