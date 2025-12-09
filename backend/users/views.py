from django.shortcuts import redirect
from django.urls import reverse
from authlib.integrations.django_client import OAuth
from django.http import JsonResponse
from django.conf import settings
from django.contrib.auth import login as django_login
from django.contrib.auth.models import User
from rest_framework import generics, permissions
from .models import UserProfile
from .serializers import UserProfileSerializer
import os

oauth = OAuth()
oauth.register(
    name='google',
    client_id=settings.AUTHLIB_OAUTH_CLIENTS['google']['client_id'],
    client_secret=settings.AUTHLIB_OAUTH_CLIENTS['google']['client_secret'],
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

def login(request):
    redirect_uri = request.build_absolute_uri(reverse('auth_callback'))
    return oauth.google.authorize_redirect(request, redirect_uri)

def callback(request):
    token = oauth.google.authorize_access_token(request)
    user_info = token.get('userinfo')
    
    if not user_info:
        return JsonResponse({'error': 'Failed to fetch user info'}, status=400)

    email = user_info.get('email')
    if not email:
        return JsonResponse({'error': 'No email provided by Google'}, status=400)

    # Get or Create User
    try:
        user, created = User.objects.get_or_create(username=email, defaults={
            'email': email,
            'first_name': user_info.get('given_name', ''),
            'last_name': user_info.get('family_name', '')
        })
        
        # Log the user in
        django_login(request, user)

        # --- Attempt to fetch extra profile data from People API ---
        try:
            # We need to make a separate call to the People API
            resp = oauth.google.get(
                'https://people.googleapis.com/v1/people/me?personFields=phoneNumbers,birthdays,addresses',
                token=token
            )
            if resp.status_code == 200:
                people_data = resp.json()
                profile, _ = UserProfile.objects.get_or_create(user=user)
                updated = False

                # 1. Phone Number
                if not profile.phone_number:
                    phones = people_data.get('phoneNumbers', [])
                    if phones:
                        profile.phone_number = phones[0].get('value')
                        updated = True
                
                # 2. Date of Birth
                if not profile.date_of_birth:
                    birthdays = people_data.get('birthdays', [])
                    if birthdays:
                        # Google returns {year, month, day}
                        date_obj = birthdays[0].get('date', {})
                        if date_obj.get('year') and date_obj.get('month') and date_obj.get('day'):
                            profile.date_of_birth = f"{date_obj['year']}-{date_obj['month']}-{date_obj['day']}"
                            updated = True

                # 3. Address
                if not profile.address: # Only fill if empty to avoid overwriting user edits
                    addresses = people_data.get('addresses', [])
                    if addresses:
                        addr = addresses[0]
                        profile.address = addr.get('streetAddress', '')
                        profile.city = addr.get('city', '')
                        profile.province = addr.get('region', '')
                        profile.postal_code = addr.get('postalCode', '')
                        profile.country = addr.get('country', 'Canada')
                        updated = True
                
                if updated:
                    profile.save()
                    print(f"Updated profile for {email} from Google data")

        except Exception as e:
            print(f"Failed to fetch People API data: {e}")
        # -----------------------------------------------------------
        
        # Redirect to frontend
        frontend_url = os.getenv('FRONTEND_URL', 'http://localhost:5173')
        return redirect(frontend_url)
        
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=500)

def logout(request):
    request.session.pop('user', None)
    return JsonResponse({'status': 'logged_out'})

class UserProfileView(generics.RetrieveUpdateAPIView):
    """
    Retrieve or update the authenticated user's profile.
    """
    serializer_class = UserProfileSerializer
    permission_classes = [permissions.IsAuthenticated]

    def get_object(self):
        # Ensure profile exists (though signal handles creation)
        profile, created = UserProfile.objects.get_or_create(user=self.request.user)
        return profile
