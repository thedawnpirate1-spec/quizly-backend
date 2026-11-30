"""Quiz API endpoints."""

import logging

from rest_framework.exceptions import ValidationError
from rest_framework.generics import ListAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Quiz
from .permissions import IsOwner
from .serializers import QuizCreateSerializer, QuizSerializer, QuizUpdateSerializer
from .services import create_quiz

logger = logging.getLogger(__name__)


class QuizListView(ListAPIView):
    """List only the authenticated user's quizzes without pagination."""

    serializer_class = QuizSerializer

    def get_queryset(self):
        """Prefetch questions to avoid one query per quiz."""
        return Quiz.objects.filter(owner=self.request.user).prefetch_related("questions")

    def post(self, request):
        """Generate synchronously and return the documented full representation."""
        serializer = QuizCreateSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        try:
            quiz = create_quiz(request.user, serializer.validated_data["url"])
        except ValidationError:
            raise
        except Exception as exc:
            logger.error("Quiz generation failed (%s)", type(exc).__name__)
            return Response({"detail": "Quiz generation failed. Please try again."}, status=500)
        return Response(QuizSerializer(quiz).data, status=201)


class QuizDetailView(RetrieveUpdateDestroyAPIView):
    """Read, partially update or delete an owned quiz."""

    queryset = Quiz.objects.prefetch_related("questions")
    serializer_class = QuizSerializer
    permission_classes = [IsAuthenticated, IsOwner]
    http_method_names = ["get", "patch", "delete", "head", "options"]

    def partial_update(self, request, *args, **kwargs):
        """Validate only editable fields and return the full updated quiz."""
        quiz = self.get_object()
        serializer = QuizUpdateSerializer(quiz, data=request.data, partial=True)
        serializer.is_valid(raise_exception=True)
        serializer.save()
        return Response(QuizSerializer(quiz).data)
