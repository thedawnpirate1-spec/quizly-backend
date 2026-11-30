"""Download a single YouTube audio track into a request-local directory."""

from pathlib import Path
from shutil import which

from rest_framework.exceptions import ValidationError
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError, ExtractorError

from .youtube import canonical_url


def validate_video(info):
    """Refuse playlists, upcoming events and running livestreams."""
    if not info or info.get("_type") == "playlist":
        raise ValidationError({"url": "An individual video is required."})
    if info.get("is_live") or info.get("live_status") in {"is_live", "is_upcoming", "post_live"}:
        raise ValidationError({"url": "Live or upcoming videos are not supported."})


def read_metadata(downloader, url):
    """Report videos YouTube refuses to serve as invalid input, not as server errors."""
    try:
        return downloader.extract_info(url, download=False)
    except DownloadError as exc:
        error = exc.exc_info[1] if exc.exc_info else None
        if isinstance(error, ExtractorError) and error.expected and error.cause is None:
            message = "This video is unavailable or cannot be accessed."
            raise ValidationError({"url": message}) from exc
        raise


def download_options(directory):
    """Use installed EJS scripts and Node without downloading arbitrary helpers."""
    return {
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "js_runtimes": {"node": {}},
        "socket_timeout": 30,
        "retries": 2,
        "outtmpl": str(Path(directory) / "audio.%(ext)s"),
        "postprocessors": [{"key": "FFmpegExtractAudio", "preferredcodec": "wav"}],
    }


def download_audio(url, directory):
    """Download only after checking trusted metadata; let infrastructure errors propagate."""
    if not which("ffmpeg") or not which("node"):
        raise RuntimeError("FFmpeg and Node must be available on PATH.")
    url = canonical_url(url)
    with YoutubeDL(download_options(directory)) as downloader:
        validate_video(read_metadata(downloader, url))
        downloader.extract_info(url, download=True)
    audio = Path(directory) / "audio.wav"
    if not audio.is_file():
        raise RuntimeError("The downloader did not produce an audio file.")
    return audio
