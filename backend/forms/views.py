from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from django.http import HttpResponse
from .models import GovernmentForm, UserSubmission
from .serializers import GovernmentFormSerializer, UserSubmissionSerializer
from .services import generate_pdf, AIServiceClient, fill_pdf_document
import json
import traceback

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

class AnalyzeDocumentView(views.APIView):
    """
    View to upload a document and get AI-analyzed text/data with auto-fill suggestions.
    """
    permission_classes = [AllowAny] # Lock down later
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        
        if not file_obj:
            return Response({"error": "No file provided"}, status=status.HTTP_400_BAD_REQUEST)

        # Mock User Profile (In production, fetch this from request.user.profile)
        user_profile = {
            "first_name": "Noah",
            "last_name": "Oost",
            "full_name": "Noah Oost",
            "email": "noah@example.com",
            "phone_number": "555-0123",
            "address": "123 Maple Street, Toronto, ON",
            "city": "Toronto",
            "province": "Ontario",
            "postal_code": "M5V 2T6",
            "country": "Canada",
            "date_of_birth": "1995-05-15",
            "social_insurance_number": "123 456 789"
        }

        client = AIServiceClient()
        try:
            # 1. Analyze the document
            result = client.analyze_document(file_obj)
            
            # 2. Auto-fill logic
            fields = result.get('fields', [])
            enhanced_fields = []
            
            for field in fields:
                key = field.get('key', '')
                # Simple exact match on keys (can be improved with fuzzy matching)
                val = user_profile.get(key)
                
                field_data = {
                    "label": field.get('label'),
                    "key": key,
                    "value": val if val else "",
                    "status": "filled" if val else "empty"
                }
                enhanced_fields.append(field_data)
            
            result['fields'] = enhanced_fields
            
            return Response(result, status=status.HTTP_200_OK)
            
        except Exception as e:
            traceback.print_exc() 
            return Response({"error": str(e)}, status=status.HTTP_503_SERVICE_UNAVAILABLE)

class GenerateFilledPDFView(views.APIView):
    """
    View to generate a filled PDF from an uploaded file and provided field data.
    """
    permission_classes = [AllowAny]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        field_data_json = request.data.get('fields')

        if not file_obj or not field_data_json:
             return Response({"error": "File and fields data required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            field_data = json.loads(field_data_json)
            
            pdf_content = fill_pdf_document(file_obj, field_data)
            
            response = HttpResponse(pdf_content, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="filled_form.pdf"'
            return response

        except Exception as e:
            traceback.print_exc()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
