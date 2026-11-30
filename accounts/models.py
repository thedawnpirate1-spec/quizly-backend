"""User with database-enforced case-insensitive email uniqueness."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower


class User(AbstractUser):
    """Keep username authentication while requiring a unique email address."""

    email = models.EmailField(blank=False)

    class Meta:
        constraints = [models.UniqueConstraint(Lower("email"), name="unique_user_email_ci")]

    def clean(self):
        """Normalize admin input before checking database constraints."""
        super().clean()
        self.email = self.email.strip().lower()

    def save(self, *args, **kwargs):
        """Normalize email consistently across normal account-writing paths."""
        self.email = self.email.strip().lower()
        return super().save(*args, **kwargs)
