"""Synchronous processing with short atomic writes and automatic cleanup."""

from tempfile import TemporaryDirectory

from django.conf import settings
from django.db import transaction

from .generation import generate_quiz
from .media import download_audio
from .models import Question, Quiz
from .transcription import transcribe


def create_quiz(owner, url):
    """Finish external processing before opening a database transaction."""
    if not settings.GEMINI_API_KEY:
        raise RuntimeError("GEMINI_API_KEY is not configured.")
    with TemporaryDirectory(prefix="quizly-") as directory:
        audio = download_audio(url, directory)
        transcript = transcribe(audio)
        generated = generate_quiz(transcript)
    return save_quiz(owner, url, generated)


@transaction.atomic
def save_quiz(owner, url, generated):
    """Persist all eleven objects together, or none of them."""
    quiz = Quiz.objects.create(
        owner=owner, video_url=url, title=generated.title, description=generated.description
    )
    for position, question in enumerate(generated.questions, start=1):
        Question.objects.create(quiz=quiz, position=position, **question.model_dump())
    return quiz
