from django.test import TestCase, Client
from django.contrib.auth.models import User
from django.core.files.uploadedfile import SimpleUploadedFile
from users.models import UserProfile
from forms.services import AIServiceClient
from unittest.mock import patch
import json

class IntegrationWorkflowTest(TestCase):
    def setUp(self):
        # 1. Simulate User Creation (as if via OAuth)
        self.username = "testuser@example.com"
        self.password = "password123"
        self.user = User.objects.create_user(username=self.username, email=self.username, password=self.password)
        
        # Verify Profile was created by signal
        self.assertTrue(UserProfile.objects.filter(user=self.user).exists())
        self.client = Client()
        
    def test_full_user_workflow(self):
        # 2. Login
        login_success = self.client.login(username=self.username, password=self.password)
        self.assertTrue(login_success)

        # 3. Update Profile (Simulate User Input)
        profile_data = {
            "first_name": "Test",
            "last_name": "User",
            "phone_number": "555-9999",
            "address": "123 Test Lane",
            "city": "Testville",
            "province": "Ontario",
            "postal_code": "T3S 1T1",
            "country": "Canada",
            "social_insurance_number": "999 999 999"
        }
        
        response = self.client.patch(
            '/auth/profile/', 
            data=json.dumps(profile_data),
            content_type='application/json'
        )
        
        if response.status_code == 404:
             print("Profile URL not found")
        
        self.assertEqual(response.status_code, 200)
        self.user.refresh_from_db()
        self.assertEqual(self.user.profile.social_insurance_number, "999 999 999")

        # 4. Analyze Document with Profile Data
        with patch('forms.views.AIServiceClient') as MockClient:
            # Setup Mock
            mock_instance = MockClient.return_value
            mock_instance.analyze_document.return_value = {
                "summary": "Test Document",
                "fields": [
                    {"label": "SIN", "key": "social_insurance_number"},
                    {"label": "First Name", "key": "first_name"}
                ],
                "raw_text": "..."
            }

            # Upload a dummy file
            file_content = b"%PDF-1.4 dummy content"
            uploaded_file = SimpleUploadedFile("test_form.pdf", file_content, content_type="application/pdf")

            response = self.client.post(
                '/api/analyze-document/',
                {'file': uploaded_file}
            )
            
            self.assertEqual(response.status_code, 200)
            
            data = response.json()
            
            # 5. Assertion: Check Autocomplete
            # We expect the 'fields' in the response to now contain values from the profile
            fields = {f['key']: f for f in data['fields']}
            
            self.assertEqual(fields['social_insurance_number']['value'], "999 999 999")
            self.assertEqual(fields['social_insurance_number']['status'], "filled")
            self.assertEqual(fields['first_name']['value'], "Test") # Should match profile/user first name
