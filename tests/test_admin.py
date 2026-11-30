"""Account creation through the Django admin."""

from django.contrib.auth import get_user_model


def add_user(admin_client, username, email):
    """Submit the admin add-account form."""
    data = {"username": username, "email": email, "usable_password": "true"}
    data |= {"password1": "Long-Pass-123", "password2": "Long-Pass-123"}
    return admin_client.post("/admin/accounts/user/add/", data)


def test_admin_add_user_requires_email(admin_client):
    """An account without email would collide with the next one."""
    assert add_user(admin_client, "first", "").status_code == 200
    assert not get_user_model().objects.filter(username="first").exists()


def test_admin_add_user_enforces_unique_email(admin_client):
    """Normalize the address and report case variants as form errors."""
    assert add_user(admin_client, "first", "New@Example.com").status_code == 302
    assert get_user_model().objects.get(username="first").email == "new@example.com"
    assert add_user(admin_client, "second", "NEW@example.com").status_code == 200
    assert not get_user_model().objects.filter(username="second").exists()
