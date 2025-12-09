from rest_framework import generics
from .models import DiagnosticQuiz
from .serializers import QuizSerializer

class QuizListView(generics.ListAPIView):
    queryset = DiagnosticQuiz.objects.all()
    serializer_class = QuizSerializer

class QuizDetailView(generics.RetrieveAPIView):
    queryset = DiagnosticQuiz.objects.all()
    serializer_class = QuizSerializer
    lookup_field = 'slug'