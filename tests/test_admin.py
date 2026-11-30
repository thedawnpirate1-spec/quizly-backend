"""Account and quiz maintenance through the Django admin."""

import pytest
from django.contrib.auth import get_user_model

from quizzes.models import Question, Quiz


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


def quiz_form(admin_client, positions):
    """Build the admin quiz form with one question per given position."""
    owner = get_user_model().objects.get(username="admin")
    data = {"owner": owner.pk, "title": "Title", "description": "Text"}
    data |= {"video_url": "https://www.youtube.com/watch?v=abcdefghijk"}
    data |= {"questions-TOTAL_FORMS": len(positions), "questions-INITIAL_FORMS": 0}
    data |= {"questions-MIN_NUM_FORMS": 10, "questions-MAX_NUM_FORMS": 10}
    for index, position in enumerate(positions):
        data |= question_form(f"questions-{index}-", position)
    return data


def question_form(prefix, position):
    """Fill one inline question."""
    values = {"position": position, "question_title": f"Question {position}", "answer": "a"}
    values["question_options"] = '["a", "b", "c", "d"]'
    return {prefix + name: value for name, value in values.items()}


def test_admin_saves_complete_quiz(admin_client):
    """Ten ordered questions can be created together with their quiz."""
    response = admin_client.post("/admin/quizzes/quiz/add/", quiz_form(admin_client, range(1, 11)))
    assert response.status_code == 302
    assert Question.objects.count() == 10


@pytest.mark.parametrize("positions", [range(1, 10), [1] * 10, range(2, 12)])
def test_admin_rejects_broken_quiz(admin_client, positions):
    """Missing questions, repeated or out-of-range positions stay form errors."""
    response = admin_client.post("/admin/quizzes/quiz/add/", quiz_form(admin_client, positions))
    assert response.status_code == 200
    assert not Quiz.objects.exists()


def test_admin_edits_single_question(admin_client):
    """One question can be changed without resubmitting its quiz."""
    admin_client.post("/admin/quizzes/quiz/add/", quiz_form(admin_client, range(1, 11)))
    question = Question.objects.first()
    url = f"/admin/quizzes/question/{question.pk}/change/"
    assert admin_client.post(url, question_form("", 1) | {"answer": "b"}).status_code == 302
    assert Question.objects.get(pk=question.pk).answer == "b"
