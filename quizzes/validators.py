"""Shared validation for API, generated content and Django admin."""

from django.core.exceptions import ValidationError


def validate_plain_text(value):
    """Reject markup delimiters because the supplied frontend uses innerHTML."""
    if not isinstance(value, str) or not value.strip():
        raise ValidationError("Text must not be empty.")
    if "<" in value or ">" in value:
        raise ValidationError("HTML and angle brackets are not supported.")


def validate_options(value):
    """Require exactly four distinct plain-text choices."""
    if not isinstance(value, list) or len(value) != 4:
        raise ValidationError("Exactly four options are required.")
    for option in value:
        validate_plain_text(option)
        if len(option) > 1000:
            raise ValidationError("Options must not exceed 1000 characters.")
    if len({option.strip().casefold() for option in value}) != 4:
        raise ValidationError("Answer options must be distinct.")
