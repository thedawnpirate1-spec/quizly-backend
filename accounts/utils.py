"""Account persistence and frontend-compatible errors."""

from django.contrib.auth import authenticate
from django.db import IntegrityError, transaction
from rest_framework.exceptions import AuthenticationFailed, ValidationError


def authenticate_credentials(data):
    """Reject malformed credentials before passing them to Django's backend."""
    if not isinstance(data, dict):
        raise AuthenticationFailed("Invalid username or password.")
    values = [data.get("username"), data.get("password")]
    if not all(isinstance(value, str) and value for value in values):
        raise AuthenticationFailed("Invalid username or password.")
    user = authenticate(username=values[0], password=values[1])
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
