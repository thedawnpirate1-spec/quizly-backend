"""Consistent cookie creation and deletion."""

from django.conf import settings
from django.utils import timezone


def set_token_cookie(response, name, token):
    """Keep JWTs inaccessible to browser JavaScript."""
    age = max(0, int(token["exp"] - timezone.now().timestamp()))
    response.set_cookie(
        name,
        str(token),
        max_age=age,
        httponly=True,
        secure=settings.AUTH_COOKIE_SECURE,
        samesite="Lax",
        path="/api/",
    )
    return response


def clear_token_cookies(response):
    """Delete cookies using the same path used during login."""
    for name in ("access_token", "refresh_token"):
        response.delete_cookie(name, path="/api/", samesite="Lax")
    return response
