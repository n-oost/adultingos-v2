from rest_framework import serializers
from .models import GovernmentForm, Section, Question, UserSubmission

class QuestionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Question
        fields = ['id', 'identifier', 'text', 'help_text', 'field_type', 'options', 'is_required', 'order']

class SectionSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)

    class Meta:
        model = Section
        fields = ['id', 'title', 'description', 'order', 'questions']

class GovernmentFormSerializer(serializers.ModelSerializer):
    sections = SectionSerializer(many=True, read_only=True)

    class Meta:
        model = GovernmentForm
        fields = ['id', 'form_id', 'title', 'description', 'version', 'sections', 'pdf_template']

class UserSubmissionSerializer(serializers.ModelSerializer):
    form_title = serializers.CharField(source='form.title', read_only=True)
    form_form_id = serializers.CharField(source='form.form_id', read_only=True)

    class Meta:
        model = UserSubmission
        fields = ['id', 'user', 'form', 'form_title', 'form_form_id', 'data', 'status', 'created_at', 'updated_at']
        read_only_fields = ['user', 'created_at', 'updated_at']

    def create(self, validated_data):
        # Assign the current user if authenticated
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            validated_data['user'] = request.user
        return super().create(validated_data)
