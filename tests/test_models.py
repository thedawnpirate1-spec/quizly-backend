"""Shared model and database invariants."""

import pytest
from django.contrib.auth import get_user_model
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from quizzes.models import Question
from quizzes.validators import validate_options


@pytest.mark.django_db
def test_email_unique_in_database():
    """Enforce case-insensitive uniqueness even outside the API serializer."""
    get_user_model().objects.create_user("one", "same@example.com", "Study123")
    with pytest.raises(IntegrityError), transaction.atomic():
        get_user_model().objects.create_user("two", "SAME@example.com", "Study123")


@pytest.mark.django_db
def test_user_normalizes_email():
    """Admin/manager writes share API normalization."""
    user = get_user_model().objects.create_user("one", " Mixed@Example.COM ", "Study123")
    user.refresh_from_db()
    assert user.email == "mixed@example.com"


@pytest.mark.parametrize("options", [["a"] * 4, ["a", "b"], ["a", "b", "c", "<x>"]])
def test_invalid_options(options):
    """Reject incomplete, duplicate and HTML answer options."""
    with pytest.raises(ValidationError):
        validate_options(options)


def test_wrong_answer():
    """The correct answer must be one of the options."""
    question = Question(position=1, question_options=["a", "b", "c", "d"], answer="x")
    with pytest.raises(ValidationError):
        question.clean()
