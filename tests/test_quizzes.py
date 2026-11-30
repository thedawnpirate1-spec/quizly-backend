"""Quiz ownership and API contract tests."""

import pytest
from django.contrib.auth import get_user_model

pytestmark = pytest.mark.django_db


@pytest.fixture
def quiz(client):
    """Create an owned quiz and authenticate through the actual login endpoint."""
    from quizzes.models import Quiz

    user = get_user_model().objects.create_user("owner", "owner@example.com", "Study123")
    client.post("/api/login/", {"username": "owner", "password": "Study123"}, format="json")
    return Quiz.objects.create(
        owner=user,
        title="Science",
        description="A science quiz",
        video_url="https://www.youtube.com/watch?v=abcdefghijk",
    )


def test_list_and_detail(client, quiz):
    """Return plain arrays and the expected nested representation."""
    response = client.get("/api/quizzes/")
    assert response.status_code == 200
    assert response.json()[0]["id"] == quiz.pk
    assert client.get(f"/api/quizzes/{quiz.pk}/").json()["questions"] == []


def test_update_and_delete(client, quiz):
    """Allow title/description updates and return an empty deletion response."""
    url = f"/api/quizzes/{quiz.pk}/"
    response = client.patch(url, {"title": "New title"}, format="json")
    assert response.status_code == 200
    assert response.json()["title"] == "New title"
    response = client.delete(url)
    assert response.status_code == 204
    assert not response.content


@pytest.mark.parametrize("method", ["get", "patch", "delete"])
def test_foreign_quiz_forbidden(client, quiz, method):
    """Differentiate ownership failures from missing objects."""
    other = get_user_model().objects.create_user("other", "other@example.com", "Study123")
    quiz.owner = other
    quiz.save()
    assert getattr(client, method)(f"/api/quizzes/{quiz.pk}/").status_code == 403
    assert client.get("/api/quizzes/99999/").status_code == 404
    assert client.get("/api/quizzes/").json() == []


def test_html_and_readonly_fields_rejected(client, quiz):
    """Reject markup and prevent ownership or question mutation through PATCH."""
    url = f"/api/quizzes/{quiz.pk}/"
    assert client.patch(url, {"title": "<img src=x onerror=alert(1)>"}).status_code == 415
    assert client.patch(url, {"title": "<script>x</script>"}, format="json").status_code == 400
    assert client.patch(url, {"owner": 999}, format="json").status_code == 400
    assert client.put(url, {}, format="json").status_code == 405


def test_logout_revokes_access(client, quiz):
    """Previously issued access tokens stop working immediately after logout."""
    token = client.cookies["access_token"].value
    assert client.post("/api/logout/").status_code == 200
    client.cookies["access_token"] = token
    assert client.get("/api/quizzes/").status_code == 401
