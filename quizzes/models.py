"""Owner-scoped quizzes and ordered multiple-choice questions."""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models

from .validators import validate_options, validate_plain_text


class Quiz(models.Model):
    """A generated quiz belonging to exactly one account."""

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE)
    title = models.CharField(max_length=200, validators=[validate_plain_text])
    description = models.TextField(max_length=4000, validators=[validate_plain_text])
    video_url = models.URLField(max_length=200)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at", "-id"]

    def __str__(self):
        """Identify quizzes in the admin."""
        return self.title

    def save(self, *args, **kwargs):
        """Validate normal ORM writes as well as form writes."""
        self.full_clean()
        return super().save(*args, **kwargs)


class Question(models.Model):
    """One ordered question with four options and one correct answer."""

    quiz = models.ForeignKey(Quiz, related_name="questions", on_delete=models.CASCADE)
    position = models.PositiveSmallIntegerField()
    question_title = models.CharField(max_length=1000, validators=[validate_plain_text])
    question_options = models.JSONField(validators=[validate_options])
    answer = models.CharField(max_length=1000, validators=[validate_plain_text])
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["position", "id"]
        constraints = [models.UniqueConstraint(fields=["quiz", "position"], name="quiz_position")]

    def clean(self):
        """Keep the correct answer and ordering within the quiz contract."""
        if isinstance(self.question_options, list) and self.answer not in self.question_options:
            raise ValidationError({"answer": "The answer must match an option exactly."})
        if self.position is None or not 1 <= self.position <= 10:
            raise ValidationError({"position": "Position must be between 1 and 10."})

    def save(self, *args, **kwargs):
        """Apply shared validation on individual question writes."""
        self.full_clean()
        return super().save(*args, **kwargs)

    def __str__(self):
        """Display the question text in admin lists."""
        return self.question_title
