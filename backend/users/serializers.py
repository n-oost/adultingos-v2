from rest_framework import serializers
from django.contrib.auth.models import User
from .models import UserProfile

class UserProfileSerializer(serializers.ModelSerializer):
    # Read-only fields from the User model
    username = serializers.CharField(source='user.username', read_only=True)
    email = serializers.EmailField(source='user.email', read_only=True) # We might want to allow editing email later
    
    # Allow editing name via profile endpoint
    first_name = serializers.CharField(source='user.first_name')
    last_name = serializers.CharField(source='user.last_name')

    class Meta:
        model = UserProfile
        fields = [
            'username', 'email', 'first_name', 'last_name',
            'date_of_birth', 'phone_number',
            'address', 'city', 'province', 'postal_code', 'country',
            'social_insurance_number'
        ]

    def update(self, instance, validated_data):
        # Handle nested User updates
        user_data = {}
        if 'user' in validated_data:
            user_data = validated_data.pop('user')
        
        # Update UserProfile fields
        for attr, value in validated_data.items():
            setattr(instance, attr, value)
        instance.save()

        # Update User fields
        user = instance.user
        if 'first_name' in user_data:
            user.first_name = user_data['first_name']
        if 'last_name' in user_data:
            user.last_name = user_data['last_name']
        user.save()

        return instance
