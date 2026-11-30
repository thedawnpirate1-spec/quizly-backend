"""Audio download behavior without contacting YouTube."""

from unittest.mock import MagicMock, patch

import pytest
from rest_framework.exceptions import ValidationError
from yt_dlp.utils import DownloadError, ExtractorError

from quizzes.media import download_audio, validate_video


def test_download_audio(tmp_path):
    """Use Node and produce a WAV file in the request's private directory."""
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
    with pytest.raises(ValidationError):
        validate_video(info)


def download_with_error(tmp_path, error):
    """Run the adapter while yt-dlp fails during the metadata request."""
    downloader = MagicMock()
    downloader.extract_info.side_effect = DownloadError("failed", (type(error), error, None))
    with (
        patch("quizzes.media.YoutubeDL") as factory,
        patch("quizzes.media.which", return_value="tool"),
    ):
        factory.return_value.__enter__.return_value = downloader
        download_audio("https://youtu.be/abcdefghijk", tmp_path)


def test_unavailable_video_is_invalid_input(tmp_path):
    """A video YouTube refuses to serve is a bad URL, not a server failure."""
    with pytest.raises(ValidationError):
        download_with_error(tmp_path, ExtractorError("unavailable", expected=True))


@pytest.mark.parametrize(
    "error",
    [ExtractorError("offline", expected=True, cause=OSError()), ExtractorError("bug"), OSError()],
)
def test_infrastructure_errors_propagate(tmp_path, error):
    """Network problems and extractor bugs stay server errors."""
    with pytest.raises(DownloadError):
        download_with_error(tmp_path, error)
