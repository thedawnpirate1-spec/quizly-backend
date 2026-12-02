"""Download a single YouTube audio track into a request-local directory."""

from pathlib import Path
from shutil import which

from rest_framework.exceptions import ValidationError
from yt_dlp import YoutubeDL
from yt_dlp.utils import DownloadError, ExtractorError

from .youtube import canonical_url

SERVICE_FAILURES = (
    "not a bot",
    "captcha",
    "rate limit",
    "rate-limit",
    "too many requests",
    "try again later",
    "ip is likely being blocked",
    "http error 429",
)
VIDEO_FAILURES = (
    "video unavailable",
    "private video",
    "video has been removed",
    "video is not available",
    "video does not exist",
    "age-restricted",
    "confirm your age",
    "not made this video available in your country",
)


def is_video_input_error(error):
    """Classify only recognized video restrictions; preserve unknown service failures."""
    if not isinstance(error, ExtractorError) or not error.expected or error.cause is not None:
        return False
    message = str(error).casefold()
    if any(fragment in message for fragment in SERVICE_FAILURES):
        return False
    return any(fragment in message for fragment in VIDEO_FAILURES)


def validate_video(info):
    """Refuse playlists, upcoming events and running livestreams."""
    if not info or info.get("_type") == "playlist":
        raise ValidationError({"url": "An individual video is required."})
    if info.get("is_live") or info.get("live_status") in {"is_live", "is_upcoming", "post_live"}:
        raise ValidationError({"url": "Live or upcoming videos are not supported."})


def extract_video(downloader, url, download=False):
    """Apply the same conservative error mapping to metadata and audio extraction."""
    try:
        return downloader.extract_info(url, download=download)
    except DownloadError as exc:
        error = exc.exc_info[1] if exc.exc_info else None
        if is_video_input_error(error):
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
        validate_video(extract_video(downloader, url))
        extract_video(downloader, url, download=True)
    audio = Path(directory) / "audio.wav"
    if not audio.is_file():
        raise RuntimeError("The downloader did not produce an audio file.")
    return audio
