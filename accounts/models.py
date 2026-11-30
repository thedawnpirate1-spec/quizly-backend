"""User with database-enforced case-insensitive email uniqueness."""

from django.contrib.auth.models import AbstractUser
from django.db import models
from django.db.models.functions import Lower


class User(AbstractUser):
    """Keep username authentication while requiring a unique email address."""

    email = models.EmailField(blank=False)

    class Meta:
        constraints = [models.UniqueConstraint(Lower("email"), name="unique_user_email_ci")]
