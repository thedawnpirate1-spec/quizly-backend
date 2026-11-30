"""Whisper adapter behavior with deterministic local models."""

from unittest.mock import Mock, patch

import pytest


def test_transcribe():
    """Use CPU-safe inference and return stripped transcript text."""
    from quizzes.transcription import transcribe

    model = Mock()
    model.transcribe.return_value = {"text": " Science lesson "}
    with patch("quizzes.transcription.load_model", return_value=model):
        assert transcribe("audio.wav") == "Science lesson"
    model.transcribe.assert_called_once_with("audio.wav", fp16=False)


def test_empty_transcript():
    """Do not generate quizzes from videos without recognizable speech."""
    from quizzes.transcription import transcribe

    model = Mock()
    model.transcribe.return_value = {"text": " "}
    with patch("quizzes.transcription.load_model", return_value=model), pytest.raises(ValueError):
        transcribe("audio.wav")
