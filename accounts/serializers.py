"""Account input validation."""

import re

from django.contrib.auth.validators import UnicodeUsernameValidator
from rest_framework import serializers

from .models import User


class LoginSerializer(serializers.Serializer):
    """Reject missing, null-byte and unencodable credentials before authentication."""

    username = serializers.CharField(trim_whitespace=False)
    password = serializers.CharField(trim_whitespace=False)


class RegistrationSerializer(serializers.ModelSerializer):
    """Validate the fixed frontend registration payload."""

    username = serializers.CharField(
        min_length=3, max_length=150, validators=[UnicodeUsernameValidator()]
    )
    password = serializers.CharField(write_only=True, trim_whitespace=False)
    confirmed_password = serializers.CharField(write_only=True, trim_whitespace=False)

    class Meta:
        model = User
        fields = ("username", "email", "password", "confirmed_password")

    def validate_email(self, value):
        """Normalize email and provide a readable duplicate error."""
        value = value.strip().lower()
        if User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("This email address is already registered.")
        return value

    def validate(self, attrs):
        """Mirror the supplied frontend password rules."""
        password = attrs["password"]
        if not re.fullmatch(r"(?=.*[a-z])(?=.*[A-Z])(?=.*\d).{6,}", password):
            raise serializers.ValidationError(
                "Use 6+ characters, uppercase, lowercase and a digit."
            )
        if password != attrs["confirmed_password"]:
            raise serializers.ValidationError("Passwords do not match.")
        return attrs

    def create(self, validated_data):
        """Hash the password through Django's user manager."""
        validated_data.pop("confirmed_password")
        return User.objects.create_user(**validated_data)
