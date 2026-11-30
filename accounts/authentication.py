"""Cookie JWT authentication."""

from rest_framework_simplejwt.authentication import JWTAuthentication

from .sessions import active_session


class CookieAuthentication(JWTAuthentication):
    """Read the access token exclusively from its HttpOnly cookie."""

    def authenticate(self, request):
        """Validate the cookie when present."""
        raw = request.COOKIES.get("access_token")
        if not raw:
            return None
        token = self.get_validated_token(raw)
        active_session(token)
        return self.get_user(token), token
