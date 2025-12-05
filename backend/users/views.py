from django.shortcuts import redirect
from django.urls import reverse
from authlib.integrations.django_client import OAuth
from django.http import JsonResponse
from django.conf import settings

oauth = OAuth()
oauth.register(
    name='google',
    server_metadata_url='https://accounts.google.com/.well-known/openid-configuration',
    client_kwargs={'scope': 'openid email profile'}
)

def login(request):
    redirect_uri = request.build_absolute_uri(reverse('auth_callback'))
    return oauth.google.authorize_redirect(request, redirect_uri)

def callback(request):
    token = oauth.google.authorize_access_token(request)
    user_info = token.get('userinfo')
    request.session['user'] = user_info
    # For demonstration, we return JSON. 
    # In production, redirect to frontend with a session or token.
    # return redirect(f'http://localhost:3000/login/success?token={token}')
    return JsonResponse(user_info)

def logout(request):
    request.session.pop('user', None)
    return JsonResponse({'status': 'logged_out'})