from rest_framework import generics, filters
from django.db.models import Q # Import Q object
from .models import DiagnosticQuiz
from .serializers import QuizSerializer

class QuizListView(generics.ListAPIView):
    queryset = DiagnosticQuiz.objects.all()
    serializer_class = QuizSerializer
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'description']

    def get_queryset(self):
        queryset = super().get_queryset()
        include_french = self.request.query_params.get('include_french', 'false').lower() == 'true'

        if not include_french:
            # Define conditions for a quiz being 'French'
            # 1. Based on form_id pattern of recommended forms
            french_form_id_condition = Q(
                questions__choices__recommended_form__form_id__iregex=r'(f$|_f|fr)'
            )
            # 2. Based on keywords in the quiz title (for forms with 'N/A' form_id)
            french_title_condition = Q(
                title__iregex=r'(formule|française|français|demande)'
            )
            
            # Find quizzes that either recommend a French form OR have a French title
            french_quiz_ids = DiagnosticQuiz.objects.filter(
                french_form_id_condition | french_title_condition
            ).values_list('id', flat=True)
            
            # Exclude these identified French quizzes
            queryset = queryset.exclude(id__in=french_quiz_ids)

        return queryset

class QuizDetailView(generics.RetrieveAPIView):
    queryset = DiagnosticQuiz.objects.all()
    serializer_class = QuizSerializer
    lookup_field = 'slug'