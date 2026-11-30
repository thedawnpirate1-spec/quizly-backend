"""Account persistence and frontend-compatible errors."""

from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction
from rest_framework.exceptions import AuthenticationFailed, ValidationError

from .serializers import LoginSerializer


def authenticate_credentials(data):
    """Reject malformed credentials before passing them to Django's backend."""
    serializer = LoginSerializer(data=data)
    user = authenticate(**serializer.validated_data) if serializer.is_valid() else None
    if user is None:
        raise AuthenticationFailed("Invalid username or password.")
    return user


def save_registration(serializer):
    """Handle database uniqueness races without exposing database details."""
    try:
        with transaction.atomic():
            return serializer.save()
    except IntegrityError as exc:
        raise ValidationError({"username": ["Username or email is already registered."]}) from exc


def registration_errors(errors):
    """Add a safe summary to the field read by the supplied frontend."""
    messages = [str(message) for values in errors.values() for message in values]
    return dict(errors) | {"username": messages}
