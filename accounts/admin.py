"""Account administration."""

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin

from .models import User


@admin.register(User)
class AccountAdmin(UserAdmin):
    """Collect the required unique email when an administrator adds an account."""

    add_fieldsets = (*UserAdmin.add_fieldsets, (None, {"fields": ("email",)}))
