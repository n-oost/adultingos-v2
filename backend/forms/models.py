from django.db import models
from django.contrib.auth.models import User
from .fields import EncryptedJSONField

class GovernmentForm(models.Model):
    """
    Represents an official government form (e.g., IMM5257).
    """
    form_id = models.CharField(max_length=50, unique=True, help_text="e.g., IMM5257")
    title = models.CharField(max_length=255, help_text="e.g., Application for Visitor Visa")
    description = models.TextField(blank=True)
    pdf_template = models.FileField(upload_to='forms/templates/')
    version = models.CharField(max_length=20, default="1.0")
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.form_id} - {self.title}"

class Section(models.Model):
    """
    Logical grouping of questions within a form (e.g., 'Personal Details').
    """
    form = models.ForeignKey(GovernmentForm, on_delete=models.CASCADE, related_name='sections')
    title = models.CharField(max_length=255)
    order = models.PositiveIntegerField(default=0)
    description = models.TextField(blank=True)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.form.form_id} - {self.title}"

class Question(models.Model):
    """
    A single question in the wizard.
    """
    FIELD_TYPES = [
        ('text', 'Text'),
        ('number', 'Number'),
        ('date', 'Date'),
        ('boolean', 'Yes/No'),
        ('select', 'Dropdown'),
        ('radio', 'Radio Buttons'),
    ]

    section = models.ForeignKey(Section, on_delete=models.CASCADE, related_name='questions')
    identifier = models.CharField(max_length=100, help_text="Unique key for this question code, e.g., 'applicant_last_name'")
    text = models.TextField(help_text="The actual question text shown to the user.")
    help_text = models.TextField(blank=True, help_text="Plain language explanation/AI generated context.")
    field_type = models.CharField(max_length=20, choices=FIELD_TYPES, default='text')
    options = models.JSONField(default=dict, blank=True, help_text="Options for select/radio types. e.g., {'options': ['A', 'B']}")
    is_required = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def __str__(self):
        return f"{self.identifier} ({self.field_type})"

class PDFFieldMapping(models.Model):
    """
    Maps a Wizard Question to a specific field in the PDF.
    """
    form = models.ForeignKey(GovernmentForm, on_delete=models.CASCADE, related_name='mappings')
    question = models.ForeignKey(Question, on_delete=models.CASCADE, related_name='mappings')
    pdf_field_name = models.CharField(max_length=255, help_text="The exact field name in the PDF form.")
    transformation_rule = models.CharField(max_length=100, blank=True, help_text="Optional rule name for data format conversion (e.g., 'date_iso_to_ddmmyyyy').")

    def __str__(self):
        return f"{self.question.identifier} -> {self.pdf_field_name}"

class UserSubmission(models.Model):
    """
    Stores a user's progress on a form.
    """
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('completed', 'Completed'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='submissions', null=True, blank=True) # Allow null for guest users initially if needed
    form = models.ForeignKey(GovernmentForm, on_delete=models.CASCADE)
    data = EncryptedJSONField(default=dict, blank=True, help_text="Encrypted storage of user answers.")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return f"{self.user} - {self.form.form_id} ({self.status})"
