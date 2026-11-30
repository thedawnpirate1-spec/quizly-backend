"""Creation integration, atomic persistence and temporary file cleanup."""

from contextlib import ExitStack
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

    questions = [sample_question(i) for i in range(10)]
    return GeneratedQuiz(title="Science", description="Lesson", questions=questions)


def sample_question(number):
    """Build one valid generated question."""
    return {
        "question_title": f"Question {number}?",
        "question_options": ["A", "B", "C", "D"],
        "answer": "A",
    }


@pytest.fixture
def processing(settings, quiz_data):
    """Replace external processing while retaining real tempfiles and persistence."""
    settings.GEMINI_API_KEY = "test-key"
    with ExitStack() as stack:
        download = stack.enter_context(patch("quizzes.services.download_audio"))
        speech = stack.enter_context(patch("quizzes.services.transcribe", return_value="lesson"))
        stack.enter_context(patch("quizzes.services.generate_quiz", return_value=quiz_data))
        yield download, speech


def post_video(client):
    """Submit the same short video URL used by the compatibility tests."""
    return client.post("/api/quizzes/", {"url": "https://youtu.be/abcdefghijk"}, format="json")


def test_creation(logged_in, processing):
    """Persist the full quiz and remove the temporary workspace."""
    response = post_video(logged_in)
    directory = processing[0].call_args.args[1]
    assert response.status_code == 201
    assert len(response.json()["questions"]) == 10
    assert response.json()["video_url"] == "https://www.youtube.com/watch?v=abcdefghijk"
    assert not Path(directory).exists()
    assert Quiz.objects.count() == 1


def test_failure_cleanup(logged_in, processing):
    """Processing errors leave neither quiz rows nor temporary directories."""
    processing[1].side_effect = RuntimeError("private detail")
    response = post_video(logged_in)
    directory = processing[0].call_args.args[1]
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
    with patch("quizzes.services.Question.objects.create", side_effect=RuntimeError):
        with pytest.raises(RuntimeError):
            save_quiz(user, "https://www.youtube.com/watch?v=abcdefghijk", quiz_data)
    assert Quiz.objects.count() == 0
