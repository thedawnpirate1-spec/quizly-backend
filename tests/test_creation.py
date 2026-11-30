"""Creation integration, atomic persistence and temporary file cleanup."""

from pathlib import Path
from unittest.mock import patch

import pytest
from django.contrib.auth import get_user_model

from quizzes.models import Quiz

pytestmark = pytest.mark.django_db


@pytest.fixture
def logged_in(client):
    """Log in a real user through the public endpoint."""
    get_user_model().objects.create_user("owner", "owner@example.com", "Study123")
    client.post("/api/login/", {"username": "owner", "password": "Study123"}, format="json")
    return client


@pytest.fixture
def quiz_data():
    """Prepare valid AI output."""
    from quizzes.generation import GeneratedQuiz

    return GeneratedQuiz(
        title="Science",
        description="Lesson",
        questions=[
            {
                "question_title": f"Question {i}?",
                "question_options": ["A", "B", "C", "D"],
                "answer": "A",
            }
            for i in range(10)
        ],
    )


def test_creation(logged_in, quiz_data, settings):
    """Persist the full quiz and remove the temporary workspace."""
    settings.GEMINI_API_KEY = "test-key"
    with (
        patch("quizzes.services.download_audio") as download,
        patch("quizzes.services.transcribe", return_value="lesson"),
        patch("quizzes.services.generate_quiz", return_value=quiz_data),
    ):
        response = logged_in.post(
            "/api/quizzes/", {"url": "https://youtu.be/abcdefghijk"}, format="json"
        )
        directory = download.call_args.args[1]
    assert response.status_code == 201
    assert len(response.json()["questions"]) == 10
    assert response.json()["video_url"] == "https://www.youtube.com/watch?v=abcdefghijk"
    assert not Path(directory).exists()
    assert Quiz.objects.count() == 1


def test_failure_cleanup(logged_in, settings):
    """Processing errors leave neither quiz rows nor temporary directories."""
    settings.GEMINI_API_KEY = "test-key"
    with (
        patch("quizzes.services.download_audio") as download,
        patch("quizzes.services.transcribe", side_effect=RuntimeError("private detail")),
    ):
        response = logged_in.post(
            "/api/quizzes/", {"url": "https://youtu.be/abcdefghijk"}, format="json"
        )
        directory = download.call_args.args[1]
    assert response.status_code == 500
    assert "private detail" not in str(response.content)
    assert not Path(directory).exists()
    assert Quiz.objects.count() == 0


def test_creation_invalid_url(logged_in):
    """Bad input is rejected before downloading anything."""
    with patch("quizzes.services.download_audio") as download:
        response = logged_in.post("/api/quizzes/", {"url": "https://evil.example"}, format="json")
    assert response.status_code == 400
    download.assert_not_called()


def test_persistence_rollback(logged_in, quiz_data):
    """A failing question write rolls back the complete quiz transaction."""
    from quizzes.services import save_quiz

    user = get_user_model().objects.get(username="owner")
    with (
        patch("quizzes.services.Question.objects.create", side_effect=RuntimeError),
        pytest.raises(RuntimeError),
    ):
        save_quiz(user, "https://www.youtube.com/watch?v=abcdefghijk", quiz_data)
    assert Quiz.objects.count() == 0
