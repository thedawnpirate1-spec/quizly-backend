"""Object-level ownership enforcement."""

from rest_framework.permissions import BasePermission


class IsOwner(BasePermission):
    """Return a real 403 when another user's quiz exists."""

    def has_object_permission(self, request, view, obj):
        """Compare authenticated owner identifiers."""
        return obj.owner_id == request.user.pk
