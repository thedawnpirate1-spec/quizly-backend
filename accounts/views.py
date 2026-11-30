"""Authentication API responses."""

from rest_framework.permissions import AllowAny
from rest_framework.response import Response
from rest_framework.views import APIView

from .serializers import RegistrationSerializer
from .utils import registration_errors, save_registration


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
