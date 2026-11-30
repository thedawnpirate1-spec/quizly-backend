"""Account persistence and frontend-compatible errors."""

from django.db import IntegrityError, transaction
from rest_framework.exceptions import ValidationError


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
