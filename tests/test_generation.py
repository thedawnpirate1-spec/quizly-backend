"""Validate generated quiz structures before persistence."""

import json
from unittest.mock import MagicMock, patch

import pytest
from google.genai import types
from google.genai._api_client import BaseApiClient


@pytest.fixture
def generated():
    """Supply ten different questions with valid choices."""
    return {
        "title": "Science",
        "description": "A lesson quiz",
        "questions": [
            {
                "question_title": f"Question {number}?",
                "question_options": ["A", "B", "C", "D"],
                "answer": "A",
            }
            for number in range(10)
        ],
    }


def test_generated_schema(generated):
    """Accept a complete quiz and reject fewer than ten questions."""
    from quizzes.generation import GeneratedQuiz

    assert len(GeneratedQuiz.model_validate(generated).questions) == 10
    generated["questions"].pop()
    with pytest.raises(ValueError):
        GeneratedQuiz.model_validate(generated)


@pytest.mark.parametrize(
    "change",
    [{"answer": "wrong"}, {"question_options": ["A"] * 4}, {"question_title": "<img onerror=x>"}],
)
def test_generated_question_invalid(generated, change):
    """Do not trust schema-shaped but semantically invalid AI responses."""
    from quizzes.generation import GeneratedQuiz

    generated["questions"][0].update(change)
    with pytest.raises(ValueError):
        GeneratedQuiz.model_validate(generated)


def test_missing_key(settings):
    """Fail before attempting a paid service call when no key is configured."""
    from quizzes.generation import generate_quiz

    settings.GEMINI_API_KEY = ""
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        generate_quiz("lesson")


def test_generation_adapter(settings, generated):
    """Validate the actual text returned by the Gemini client."""
    import json

    from quizzes.generation import generate_quiz

    settings.GEMINI_API_KEY = "test-only-key"
    response = MagicMock(text=json.dumps(generated))
    with patch("quizzes.generation.genai.Client") as factory:
        factory.return_value.__enter__.return_value.models.generate_content.return_value = response
        result = generate_quiz("lesson")
    assert result.title == "Science"


def sent_request_body(generated):
    """Run the real SDK serialization and replace only the HTTP transport."""
    from quizzes.generation import generate_quiz

    reply = {"candidates": [{"content": {"parts": [{"text": json.dumps(generated)}]}}]}
    response = types.HttpResponse(headers={}, body=json.dumps(reply))
    with patch.object(BaseApiClient, "request", return_value=response) as transport:
        generate_quiz("lesson")
    return transport.call_args.args[2]


def test_request_uses_json_schema(settings, generated):
    """The Developer API rejects additional_properties inside responseSchema."""
    settings.GEMINI_API_KEY = "test-only-key"
    config = sent_request_body(generated)["generationConfig"]
    assert "responseSchema" not in config
    assert config["responseJsonSchema"]["additionalProperties"] is False


def test_options_and_answer_are_trimmed(generated):
    """Padding in model output must not break the exact answer match."""
    from quizzes.generation import GeneratedQuiz

    padded = {"question_options": [" A ", "B ", "C", "D"], "answer": "A "}
    generated["questions"][0].update(padded)
    question = GeneratedQuiz.model_validate(generated).questions[0]
    assert question.question_options == ["A", "B", "C", "D"]
    assert question.answer == "A"
