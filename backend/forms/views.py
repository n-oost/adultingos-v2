from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from django.http import HttpResponse
from .models import GovernmentForm, UserSubmission
from .serializers import GovernmentFormSerializer, UserSubmissionSerializer
from .services import generate_pdf

class GovernmentFormViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ReadOnly ViewSet for listing available government forms and their structures.
    """
    queryset = GovernmentForm.objects.all()
    serializer_class = GovernmentFormSerializer
    permission_classes = [AllowAny]

class UserSubmissionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for creating and managing user submissions.
    """
    queryset = UserSubmission.objects.all()
    serializer_class = UserSubmissionSerializer
    permission_classes = [AllowAny] # TODO: Switch to IsAuthenticated for prod

    def get_queryset(self):
        # Filter submissions by the current user if authenticated
        user = self.request.user
        if user.is_authenticated:
            return UserSubmission.objects.filter(user=user)
        return UserSubmission.objects.none() # Or handle guest sessions? For now, require auth for retrieval.

    @action(detail=True, methods=['post'])
    def generate_pdf(self, request, pk=None):
        submission = self.get_object()
        try:
            pdf_content = generate_pdf(submission)
            response = HttpResponse(pdf_content, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{submission.form.form_id}_filled.pdf"'
            return response
        except Exception as e:
            return Response({
                "error": str(e)
            }, status=status.HTTP_400_BAD_REQUEST)
