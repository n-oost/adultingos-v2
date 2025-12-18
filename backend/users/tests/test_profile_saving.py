from django.test import TestCase, Client
from django.contrib.auth.models import User
from users.models import UserProfile
import json
from django.urls import reverse

class ProfileSavingTest(TestCase):
    def setUp(self):
        self.username = "save_test_user@example.com"
        self.password = "secure_pass_123"
        self.user = User.objects.create_user(username=self.username, email=self.username, password=self.password)
        self.client = Client()
        self.client.login(username=self.username, password=self.password)
        self.url = '/auth/profile/'

    def test_data_persistence_success(self):
        """Test that valid data is correctly saved to the database."""
        payload = {
            "first_name": "UpdatedName",
            "last_name": "UpdatedLast",
            "date_of_birth": "1990-01-01",
            "phone_number": "123-456-7890",
            "social_insurance_number": "123 456 789",
            "city": "Test City"
        }
        
        response = self.client.patch(
            self.url,
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 200)
        
        # Verify persistence
        self.user.refresh_from_db()
        self.assertEqual(self.user.first_name, "UpdatedName")
        self.assertEqual(self.user.last_name, "UpdatedLast")
        self.assertEqual(str(self.user.profile.date_of_birth), "1990-01-01")
        self.assertEqual(self.user.profile.city, "Test City")

    def test_validation_invalid_date_format(self):
        """Test that sending an invalid date format returns a validation error."""
        payload = {
            "date_of_birth": "01-01-1990" # Wrong format (should be YYYY-MM-DD)
        }
        
        response = self.client.patch(
            self.url,
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        data = response.json()
        self.assertIn('date_of_birth', data)
        self.assertTrue("Date has wrong format" in data['date_of_birth'][0] or "expected a date" in data['date_of_birth'][0])

    def test_validation_field_length(self):
        """Test that exceeding max length fails."""
        payload = {
            "phone_number": "x" * 50 # Model max_length is 20
        }
        
        response = self.client.patch(
            self.url,
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 400)
        self.assertIn('phone_number', response.json())

    def test_unauthenticated_access(self):
        """Test that unauthenticated users cannot update profiles."""
        self.client.logout()
        payload = {"city": "Hacker City"}
        
        response = self.client.patch(
            self.url,
            data=json.dumps(payload),
            content_type='application/json'
        )
        
        self.assertEqual(response.status_code, 403)
