from django.db import models
from forms.models import GovernmentForm

class DiagnosticQuiz(models.Model):
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True)
    # Ideally we'd set a start_question, but circular deps might be annoying. 
    # We can just assume the first created question is start, or add a boolean flag.
    slug = models.SlugField(unique=True)

    def __str__(self):
        return self.title

class Question(models.Model):
    quiz = models.ForeignKey(DiagnosticQuiz, on_delete=models.CASCADE, related_name='questions')
    text = models.TextField()
    is_starting_question = models.BooleanField(default=False)

    def __str__(self):
        return self.text[:50]

class Choice(models.Model):
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='choices')
    text = models.CharField(max_length=255)
    
    # Navigation
    next_question = models.ForeignKey(Question, on_delete=models.SET_NULL, null=True, blank=True, related_name='incoming_choices')
    
    # Result
    recommended_form = models.ForeignKey(GovernmentForm, on_delete=models.SET_NULL, null=True, blank=True, help_text="If this choice is selected, recommend this form.")

    def __str__(self):
        return f"{self.question.id}: {self.text}"