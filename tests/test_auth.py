"""Cookie authentication, refresh and session revocation tests."""

from datetime import timedelta

import pytest
from django.contrib.auth import get_user_model
from django.utils import timezone
from rest_framework_simplejwt.token_blacklist.models import BlacklistedToken, OutstandingToken

pytestmark = pytest.mark.django_db


@pytest.fixture
def credentials():
    """Create an account for authentication tests."""
    get_user_model().objects.create_user("learner", "learner@example.com", "Study123")
    return {"username": "learner", "password": "Study123"}


def test_login(client, credentials):
    """Return user information and HttpOnly cookies without JSON tokens."""
    response = client.post("/api/login/", credentials, format="json")
    assert response.status_code == 200
    assert response.json()["user"]["username"] == "learner"
    assert "access" not in response.json()
    assert all(response.cookies[name]["httponly"] for name in ("access_token", "refresh_token"))


def test_bad_login(client, credentials):
    """Invalid credentials produce the documented 401."""
    response = client.post("/api/login/", credentials | {"password": "bad"}, format="json")
    assert response.status_code == 401


@pytest.mark.parametrize("body", [{"username": [], "password": {}}, {"username": "x"}, []])
def test_malformed_login(client, body):
    """Malformed JSON structures must not raise server errors."""
    assert client.post("/api/login/", body, format="json").status_code == 401


def test_other_session_survives_logout(client, credentials):
    """Logging out one browser does not revoke another independent login."""
    from rest_framework.test import APIClient

    other = APIClient(HTTP_ORIGIN="http://127.0.0.1:5500")
    client.post("/api/login/", credentials, format="json")
    other.post("/api/login/", credentials, format="json")
    client.post("/api/logout/")
    assert other.get("/api/quizzes/").status_code == 200


def test_refresh_without_body(client, credentials):
    """Refresh matches the frontend's bodyless POST."""
    client.post("/api/login/", credentials, format="json")
    client.cookies.pop("access_token")
    response = client.post("/api/token/refresh/")
    assert response.status_code == 200
    assert response.cookies["access_token"]["httponly"]


def test_logout_with_refresh_only(client, credentials):
    """Refresh authenticates logout even when the access cookie is invalid."""
    client.post("/api/login/", credentials, format="json")
    refresh = client.cookies["refresh_token"].value
    client.cookies["access_token"] = "expired"
    assert client.post("/api/logout/").status_code == 200
    assert not client.cookies["refresh_token"].value
    client.cookies["refresh_token"] = refresh
    assert client.post("/api/token/refresh/").status_code == 401


def test_refresh_rejects_untrusted_origin(client, credentials):
    """A simple bodyless request cannot bypass origin verification."""
    client.post("/api/login/", credentials, format="json")
    assert client.post("/api/token/refresh/", HTTP_ORIGIN="null").status_code == 403


def test_missing_refresh(client):
    """Missing authentication returns 401 and logout clears cookies."""
    assert client.post("/api/token/refresh/").status_code == 401
    response = client.post("/api/logout/")
    assert response.status_code == 401
    assert response.cookies["access_token"]["max-age"] == 0


def test_access_rejected_after_parent_expiry(client, credentials):
    """Expired or cleaned parent tokens cannot resurrect an access token."""
    from rest_framework.exceptions import AuthenticationFailed
    from rest_framework.test import APIRequestFactory

    from accounts.authentication import CookieAuthentication

    client.post("/api/login/", credentials, format="json")
    OutstandingToken.objects.update(expires_at=timezone.now() - timedelta(seconds=1))
    request = APIRequestFactory().get("/")
    request.COOKIES["access_token"] = client.cookies["access_token"].value
    with pytest.raises(AuthenticationFailed):
        CookieAuthentication().authenticate(request)


@pytest.mark.parametrize(
    "body",
    [
        r'{"username": "\ud800", "password": "x"}',
        r'{"username": "learner", "password": "\ud800"}',
    ],
)
def test_unencodable_credentials(client, credentials, body):
    """Lone surrogates are invalid credentials, not a server error."""
    response = client.post("/api/login/", body, content_type="application/json")
    assert response.status_code == 401


def test_logout_revokes_deactivated_account(client, credentials):
    """A deactivated account can still revoke its session with the refresh cookie."""
    client.post("/api/login/", credentials, format="json")
    client.cookies.pop("access_token")
    get_user_model().objects.update(is_active=False)
    assert client.post("/api/token/refresh/").status_code == 401
    assert client.post("/api/logout/").status_code == 200
    assert BlacklistedToken.objects.count() == 1


def test_logout_with_access_only(client, credentials):
    """A valid access cookie alone revokes the parent session."""
    client.post("/api/login/", credentials, format="json")
    client.cookies.pop("refresh_token")
    assert client.post("/api/logout/").status_code == 200
    assert BlacklistedToken.objects.count() == 1
