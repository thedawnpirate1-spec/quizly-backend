"""Quiz representation and limited update input."""

from rest_framework import serializers

from .models import Question, Quiz


class QuestionSerializer(serializers.ModelSerializer):
    """Expose the question fields expected by the supplied frontend."""

    class Meta:
        model = Question
        fields = ("id", "question_title", "question_options", "answer", "created_at", "updated_at")


class QuizSerializer(serializers.ModelSerializer):
    """Return a complete quiz with stable, ordered questions."""

    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Quiz
        fields = (
            "id",
            "title",
            "description",
            "video_url",
            "created_at",
            "updated_at",
            "questions",
        )


class QuizUpdateSerializer(serializers.ModelSerializer):
    """Permit only the two editable frontend fields."""

    class Meta:
        model = Quiz
        fields = ("title", "description")

    def validate(self, attrs):
        """Reject unknown fields instead of silently ignoring them."""
        if set(self.initial_data) - set(self.fields):
            raise serializers.ValidationError("Only title and description can be changed.")
        return attrs
