"""YouTube input restrictions and canonical URLs."""

import pytest
from rest_framework.exceptions import ValidationError


@pytest.mark.parametrize(
    "url",
    [
        "https://youtu.be/abcdefghijk?t=1",
        "https://www.youtube.com/watch?v=abcdefghijk&list=unused",
        "https://youtube.com/shorts/abcdefghijk",
        "https://m.youtube.com/watch?v=abcdefghijk",
    ],
)
def test_canonical_url(url):
    """Accept individual videos and emit the frontend's watch URL format."""
    from quizzes.youtube import canonical_url

    assert canonical_url(url) == "https://www.youtube.com/watch?v=abcdefghijk"


@pytest.mark.parametrize(
    "url",
    [
        "http://127.0.0.1/x",
        "https://youtube.com.evil.test/watch?v=abcdefghijk",
        "https://user@youtube.com/watch?v=abcdefghijk",
        "https://youtube.com/playlist?list=x",
        "https://youtube.com:444/watch?v=abcdefghijk",
        "https://youtu.be/short",
        "file:///etc/passwd",
    ],
)
def test_reject_url(url):
    """Reject non-YouTube destinations and malformed video IDs."""
    from quizzes.youtube import canonical_url

    with pytest.raises(ValidationError):
        canonical_url(url)
