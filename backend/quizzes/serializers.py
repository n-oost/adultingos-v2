from rest_framework import serializers
from .models import DiagnosticQuiz, Question, Choice
from forms.models import GovernmentForm

class FormRefSerializer(serializers.ModelSerializer):
    class Meta:
        model = GovernmentForm
        fields = ['id', 'form_id', 'title']

class ChoiceSerializer(serializers.ModelSerializer):
    # Flatten recommended form details for easier frontend consumption
    recommended_form = FormRefSerializer(read_only=True)
    
    class Meta:
        model = Choice
        fields = ['id', 'text', 'next_question', 'recommended_form']

class QuestionSerializer(serializers.ModelSerializer):
    choices = ChoiceSerializer(many=True, read_only=True)
    
    class Meta:
        model = Question
        fields = ['id', 'text', 'is_starting_question', 'choices']

class QuizSerializer(serializers.ModelSerializer):
    questions = QuestionSerializer(many=True, read_only=True)
    
    class Meta:
        model = DiagnosticQuiz
        fields = ['id', 'title', 'description', 'slug', 'questions']
