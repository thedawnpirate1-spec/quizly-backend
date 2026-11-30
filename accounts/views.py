"""Authentication API responses."""

from rest_framework.exceptions import AuthenticationFailed
from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .cookies import clear_token_cookies, set_token_cookie
from .serializers import RegistrationSerializer
from .sessions import issue_tokens, logout_session, read_refresh
from .utils import authenticate_credentials, registration_errors, save_registration


class PublicView(APIView):
    """Do not process stale access cookies on public authentication endpoints."""

    authentication_classes = []
    permission_classes = [AllowAny]

    def get_authenticate_header(self, request):
        """Preserve HTTP 401 for explicit authentication failures."""
        return 'Bearer realm="api"'


class RegisterView(PublicView):
    """Register an account without implicitly logging it in."""

    def post(self, request):
        """Return the documented registration response."""
        serializer = RegistrationSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(registration_errors(serializer.errors), status=400)
        save_registration(serializer)
        return Response({"detail": "User created successfully!"}, status=201)

    def handle_exception(self, exc):
        """Keep parse and persistence failures readable by the fixed frontend."""
        response = super().handle_exception(exc)
        if response.status_code == 400:
            response.data.setdefault("username", ["Registration data is invalid."])
        return response


class LoginView(PublicView):
    """Authenticate credentials and set both JWT cookies."""

    def post(self, request):
        """Never expose tokens in the JSON body."""
        user = authenticate_credentials(request.data)
        refresh = issue_tokens(user)
        info = {"id": user.pk, "username": user.username, "email": user.email}
        response = Response({"detail": "Login successfully!", "user": info})
        set_token_cookie(response, "refresh_token", refresh)
        return set_token_cookie(response, "access_token", refresh.access_token)


class RefreshView(PublicView):
    """Refresh access using only the HttpOnly refresh cookie."""

    def post(self, request):
        """Accept the frontend's empty-body request."""
        token = read_refresh(request)
        response = Response({"detail": "Token refreshed"})
        return set_token_cookie(response, "access_token", token.access_token)


class LogoutView(PublicView):
    """Revoke the current session and remove both cookies."""

    def post(self, request):
        """Clear stale cookies even when no valid session remains."""
        try:
            logout_session(request)
        except AuthenticationFailed:
            response = Response({"detail": "Authentication required."}, status=401)
        else:
            response = Response(
                {
                    "detail": "Log-Out successfully! All Tokens will be deleted. "
                    "Refresh token is now invalid."
                }
            )
        return clear_token_cookies(response)
