from rest_framework import viewsets, status, views, filters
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
    lookup_field = 'form_id'
    filter_backends = [filters.SearchFilter]
    search_fields = ['title', 'form_id', 'description']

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
            
            # Define exact or strong partial match synonyms
            synonyms = {
                'first_name': ['first name', 'given name', 'firstname', 'forename'],
                'last_name': ['last name', 'surname', 'family name', 'lastname'],
                'date_of_birth': ['date of birth', 'dob', 'birth date', 'birthdate'],
                'address': ['street address', 'residential address', 'mailing address', 'current address'],
                'city': ['city', 'municipality', 'town'],
                'province': ['province', 'territory', 'region', 'state'],
                'postal_code': ['postal code', 'zip code', 'postal', 'zip'],
                'country': ['country'],
                'social_insurance_number': ['social insurance number', 'sin'],
                'phone_number': ['phone number', 'telephone', 'mobile', 'cell'],
                'email': ['email address', 'e-mail']
            }

            def get_matching_profile_value(target_text):
                if not target_text: return None
                text = target_text.lower().replace('_', ' ')
                
                for profile_key, keywords in synonyms.items():
                    # Check for exact matches or strong keyword presence
                    if text == profile_key.replace('_', ' '):
                        return user_profile_data.get(profile_key)
                    
                    for keyword in keywords:
                        # Check if the text matches the keyword exactly or is "keyword:" (common in labels)
                        if keyword == text or text.startswith(keyword) or text.endswith(keyword):
                             return user_profile_data.get(profile_key)
                        # Also check if the text *contains* the keyword surrounded by spaces/boundaries 
                        # to avoid "first" in "first application"
                        if f" {keyword} " in f" {text} ":
                             return user_profile_data.get(profile_key)
                return None

            for field in fields:
                key = field.get('key', '')
                label = field.get('label', '')
                
                # Try finding a match using the semantic Label first (more accurate)
                val = get_matching_profile_value(label)
                
                # If no match from label, try the technical Key
                if not val:
                    val = get_matching_profile_value(key)
                
                # Fallback: Check if the key matches a profile field exactly (e.g. 'email')
                if not val and key in user_profile_data:
                    val = user_profile_data[key]

                field_data = {
                    "label": label,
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
    View to generate a filled PDF from an uploaded file OR a stored template, using provided field data.
    """
    permission_classes = [AllowAny]
    parser_classes = (MultiPartParser, FormParser)

    def post(self, request, *args, **kwargs):
        file_obj = request.FILES.get('file')
        form_id = request.data.get('form_id')
        field_data_json = request.data.get('fields')

        if not field_data_json:
             return Response({"error": "Fields data required"}, status=status.HTTP_400_BAD_REQUEST)
        
        if not file_obj and not form_id:
             return Response({"error": "Either 'file' upload or 'form_id' is required"}, status=status.HTTP_400_BAD_REQUEST)

        try:
            field_data = json.loads(field_data_json)
            
            if file_obj:
                # Use uploaded file
                pdf_content = fill_pdf_document(file_obj, field_data)
                filename = "filled_form.pdf"
            else:
                # Use stored template
                try:
                    form = GovernmentForm.objects.get(form_id=form_id)
                    if not form.pdf_template:
                        return Response({"error": "Form template not found on server."}, status=status.HTTP_404_NOT_FOUND)
                    
                    with form.pdf_template.open('rb') as f:
                         # We need to read it into a BytesIO or pass the file object
                         # fill_pdf_document handles file-like objects
                         pdf_content = fill_pdf_document(f, field_data)
                    filename = f"{form_id}_filled.pdf"
                except GovernmentForm.DoesNotExist:
                    return Response({"error": "Form ID not found."}, status=status.HTTP_404_NOT_FOUND)
            
            response = HttpResponse(pdf_content, content_type='application/pdf')
            response['Content-Disposition'] = f'attachment; filename="{filename}"'
            return response

        except ValueError as e:
            return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
        except Exception as e:
            traceback.print_exc()
            return Response({"error": str(e)}, status=status.HTTP_500_INTERNAL_SERVER_ERROR)
