from rest_framework import viewsets, status, views
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated, AllowAny
from rest_framework.parsers import MultiPartParser, FormParser
from django.http import HttpResponse
from .models import GovernmentForm, UserSubmission, Section
from .serializers import GovernmentFormSerializer, UserSubmissionSerializer, SectionSerializer # Import SectionSerializer
from .services import generate_pdf, AIServiceClient, fill_pdf_document
from users.models import UserProfile
import json
import traceback

class GovernmentFormViewSet(viewsets.ReadOnlyModelViewSet):
    """
    ReadOnly ViewSet for listing available government forms and their structures.
    """
    queryset = GovernmentForm.objects.all()
    serializer_class = GovernmentFormSerializer
    permission_classes = [AllowAny]

    @action(detail=True, methods=['get'], url_path='sections/(?P<section_order>[^/.]+)')
    def retrieve_section(self, request, pk=None, section_order=None):
        """
        Retrieves a specific section of a GovernmentForm by its order.
        """
        try:
            form = self.get_object() # This gets the GovernmentForm instance
            section = form.sections.get(order=section_order)
            serializer = SectionSerializer(section)
            return Response(serializer.data)
        except GovernmentForm.DoesNotExist:
            return Response({"detail": "Form not found."}, status=status.HTTP_404_NOT_FOUND)
        except Section.DoesNotExist:
            return Response({"detail": f"Section with order {section_order} not found in this form."}, status=status.HTTP_404_NOT_FOUND)

class UserSubmissionViewSet(viewsets.ModelViewSet):
    """
    ViewSet for creating and managing user submissions.
    """
    queryset = UserSubmission.objects.all()
    serializer_class = UserSubmissionSerializer
    permission_classes = [IsAuthenticated]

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

        # Retrieve User Profile
        user_profile_data = {}
        if request.user.is_authenticated:
            try:
                profile = request.user.profile
                user_profile_data = {
                    "first_name": request.user.first_name,
                    "last_name": request.user.last_name,
                    "full_name": f"{request.user.first_name} {request.user.last_name}".strip(),
                    "email": request.user.email,
                    "phone_number": profile.phone_number,
                    "address": profile.address,
                    "city": profile.city,
                    "province": profile.province,
                    "postal_code": profile.postal_code,
                    "country": profile.country,
                    "date_of_birth": str(profile.date_of_birth) if profile.date_of_birth else "",
                    "social_insurance_number": profile.social_insurance_number
                }
            except UserProfile.DoesNotExist:
                pass 
        else:
            # Fallback/Mock for guest users
            user_profile_data = {
                "first_name": "Guest", 
                "last_name": "User"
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
                # Try exact match
                val = user_profile_data.get(key)
                
                # Try basic fuzzy match if exact match fails
                if not val:
                    k_lower = key.lower()
                    if "first" in k_lower or "given" in k_lower: val = user_profile_data.get('first_name')
                    elif "last" in k_lower or "surname" in k_lower or "family" in k_lower: val = user_profile_data.get('last_name')
                    elif "birth" in k_lower: val = user_profile_data.get('date_of_birth')
                    elif "address" in k_lower: val = user_profile_data.get('address')
                    elif "city" in k_lower: val = user_profile_data.get('city')
                    elif "sin" in k_lower or "social" in k_lower: val = user_profile_data.get('social_insurance_number')
                    elif "phone" in k_lower: val = user_profile_data.get('phone_number')
                    elif "email" in k_lower: val = user_profile_data.get('email')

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
