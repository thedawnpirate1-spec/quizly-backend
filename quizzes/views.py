"""Quiz API endpoints."""

from rest_framework.generics import ListAPIView, RetrieveUpdateDestroyAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .models import Quiz
from .permissions import IsOwner
from .serializers import QuizSerializer, QuizUpdateSerializer


class QuizListView(ListAPIView):
    """List only the authenticated user's quizzes without pagination."""

    serializer_class = QuizSerializer

    def get_queryset(self):
        """Prefetch questions to avoid one query per quiz."""
        return Quiz.objects.filter(owner=self.request.user).prefetch_related("questions")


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
