"""Origin-based CSRF protection for the fixed, cookie-authenticated frontend."""

from django.conf import settings
from django.http import JsonResponse


class ApiOriginMiddleware:
    """Reject unsafe API requests without an explicitly trusted browser origin."""

    def __init__(self, get_response):
        """Store the next middleware callable."""
        self.get_response = get_response

    def __call__(self, request):
        """Check even bodyless refresh/logout requests before side effects."""
        unsafe = request.method not in {"GET", "HEAD", "OPTIONS"}
        if request.path.startswith("/api/") and unsafe:
            if request.headers.get("Origin") not in settings.API_TRUSTED_ORIGINS:
                return JsonResponse({"detail": "Untrusted request origin."}, status=403)
        return self.get_response(request)
