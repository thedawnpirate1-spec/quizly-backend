"""Registration contract and input validation tests."""

import pytest
from django.contrib.auth import get_user_model

pytestmark = pytest.mark.django_db
DATA = {
    "username": "student",
    "email": "Student@example.com",
    "password": "Study123",
    "confirmed_password": "Study123",
}


def test_register(client):
    """Store a hashed password and normalized email."""
    response = client.post("/api/register/", DATA, format="json")
    assert response.status_code == 201
    user = get_user_model().objects.get(username="student")
    assert user.check_password("Study123")
    assert user.email == "student@example.com"


@pytest.mark.parametrize(
    "change",
    [
        {"password": "short"},
        {"email": "bad"},
        {"confirmed_password": "wrong"},
        {"username": "a"},
        {"password": "abcdef"},
    ],
)
def test_invalid_registration(client, change):
    """Expose registration errors where the fixed frontend reads them."""
    response = client.post("/api/register/", DATA | change, format="json")
    assert response.status_code == 400
    assert response.json()["username"]
    assert get_user_model().objects.count() == 0


def test_duplicate_email(client):
    """Reject case variants of existing email addresses."""
    client.post("/api/register/", DATA, format="json")
    response = client.post("/api/register/", DATA | {"username": "other"}, format="json")
    assert response.status_code == 400


def test_malformed_json_summary(client):
    """Even parse errors carry the fixed frontend's registration summary."""
    response = client.post("/api/register/", "{", content_type="application/json")
    assert response.status_code == 400
    assert response.json()["username"]


@pytest.mark.parametrize("origin", ["", "null", "https://evil.example"])
def test_origin_required(client, origin):
    """Reject unsafe requests before account creation."""
    response = client.post("/api/register/", DATA, format="json", HTTP_ORIGIN=origin)
    assert response.status_code == 403
