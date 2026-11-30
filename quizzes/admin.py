"""Quiz and question editing with collection-level validation."""

from django.contrib import admin
from django.core.exceptions import ValidationError
from django.forms.models import BaseInlineFormSet

from .models import Question, Quiz


class QuestionFormSet(BaseInlineFormSet):
    """Keep complete quizzes at ten questions when saved in the admin."""

    def clean(self):
        """Count non-deleted, valid forms after individual validation."""
        super().clean()
        if any(self.errors):
            return
        remaining = [
            form
            for form in self.forms
            if form.cleaned_data and not form.cleaned_data.get("DELETE", False)
        ]
        if len(remaining) != 10:
            raise ValidationError("A quiz must contain exactly ten questions.")


class QuestionInline(admin.StackedInline):
    """Edit ordered questions directly inside a quiz."""

    model = Question
    formset = QuestionFormSet
    extra = 0
    min_num = 10
    max_num = 10


@admin.register(Quiz)
class QuizAdmin(admin.ModelAdmin):
    """Search quizzes and maintain all questions together."""

    list_display = ("title", "owner", "created_at")
    search_fields = ("title", "owner__username")
    inlines = [QuestionInline]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    """Allow individual edits without adding/removing questions outside a quiz."""

    list_display = ("question_title", "quiz", "position")
    readonly_fields = ("quiz", "position")

    def has_add_permission(self, request):
        """Create questions only through the complete quiz form."""
        return False

    def has_delete_permission(self, request, obj=None):
        """Prevent incomplete quizzes through standalone deletion."""
        return False
