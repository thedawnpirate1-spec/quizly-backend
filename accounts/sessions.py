"""Session-bound JWT issuance, validation and revocation."""

from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework.exceptions import AuthenticationFailed
from rest_framework_simplejwt.exceptions import TokenError
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken
from rest_framework_simplejwt.tokens import AccessToken, RefreshToken


def issue_tokens(user):
    """Bind access tokens to the original refresh identifier."""
    refresh = RefreshToken.for_user(user)
    refresh["sid"] = refresh["jti"]
    OutstandingToken.objects.filter(jti=refresh["jti"]).update(token=str(refresh))
    return refresh


def active_session(token):
    """Require an existing, unexpired, unrevoked parent belonging to the user."""
    session = OutstandingToken.objects.filter(
        jti=token.get("sid", ""),
        user_id=token.get("user_id"),
        expires_at__gt=timezone.now(),
        blacklistedtoken__isnull=True,
    ).first()
    if session is None:
        raise AuthenticationFailed("Session is invalid or expired.")
    return session


def parent_refresh(request):
    """Verify the refresh cookie and its parent session."""
    try:
        token = RefreshToken(request.COOKIES.get("refresh_token", ""))
    except TokenError as exc:
        raise AuthenticationFailed("Refresh token is invalid or missing.") from exc
    active_session(token)
    return token


def read_refresh(request):
    """Additionally require an active account before issuing access tokens."""
    token = parent_refresh(request)
    if not get_user_model().objects.filter(pk=token.get("user_id"), is_active=True).exists():
        raise AuthenticationFailed("Session is invalid or expired.")
    return token


def logout_session(request):
    """Prefer refresh, falling back to a valid access session."""
    try:
        token = parent_refresh(request)
    except AuthenticationFailed:
        try:
            token = AccessToken(request.COOKIES.get("access_token", ""))
        except TokenError as exc:
            raise AuthenticationFailed("Authentication required.") from exc
    session = active_session(token)
    BlacklistedToken.objects.get_or_create(token=session)
