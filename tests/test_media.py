"""Audio download behavior without contacting YouTube."""

from unittest.mock import MagicMock, patch

import pytest
from rest_framework.exceptions import ValidationError


def test_download_audio(tmp_path):
    """Use Node and produce a WAV file in the request's private directory."""
    from quizzes.media import download_audio

    audio = tmp_path / "audio.wav"
    audio.write_bytes(b"test")
    downloader = MagicMock()
    downloader.extract_info.return_value = {"id": "abcdefghijk", "live_status": "not_live"}
    with (
        patch("quizzes.media.YoutubeDL") as factory,
        patch("quizzes.media.which", return_value="tool"),
    ):
        factory.return_value.__enter__.return_value = downloader
        assert download_audio("https://youtu.be/abcdefghijk", tmp_path) == audio
        assert factory.call_args.args[0]["js_runtimes"] == {"node": {}}


@pytest.mark.parametrize(
    "info", [{"is_live": True}, {"live_status": "is_upcoming"}, {"_type": "playlist"}, None]
)
def test_reject_live_or_playlist(info):
    """Do not start unbounded live or multi-video downloads."""
    from quizzes.media import validate_video

    with pytest.raises(ValidationError):
        validate_video(info)
