"""Accept individual YouTube videos and normalize their identifiers."""

import re
from urllib.parse import parse_qs, urlsplit

from rest_framework.exceptions import ValidationError

HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be", "www.youtu.be"}


def canonical_url(value):
    """Validate URL authority before deriving a trusted download URL."""
    try:
        url = urlsplit(value.strip())
        valid = url.scheme in {"http", "https"} and url.hostname in HOSTS
        if not valid or url.username or url.password or url.port:
            raise ValueError("Invalid YouTube authority")
        video_id = extract_id(url)
        if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
            raise ValueError("Invalid video ID")
        return f"https://www.youtube.com/watch?v={video_id}"
    except (ValueError, AttributeError) as exc:
        raise ValidationError({"url": "Enter a valid individual YouTube video URL."}) from exc


def extract_id(url):
    """Read supported watch, short-link, shorts and embed paths."""
    parts = url.path.strip("/").split("/")
    if url.hostname in {"youtu.be", "www.youtu.be"} and len(parts) == 1:
        return parts[0]
    if url.path == "/watch":
        values = parse_qs(url.query).get("v", [])
        return values[0] if len(values) == 1 else ""
    if len(parts) == 2 and parts[0] in {"shorts", "embed", "live"}:
        return parts[1]
    return ""
