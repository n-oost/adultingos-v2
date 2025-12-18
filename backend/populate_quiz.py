import os
import django
import sys

# Setup Django Environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from forms.models import GovernmentForm, Section, Question as FormQuestion
from quizzes.models import DiagnosticQuiz, Question as QuizQuestion, Choice

def populate_data():
    print("Populating Quiz and Form Connections...")

    # 1. Ensure PPTC-153 Form Exists (re-using your logic)
    pptc_form, _ = GovernmentForm.objects.get_or_create(
        form_id="PPTC-153",
        defaults={
            "title": "Adult Simplified Renewal Passport Application",
            "description": "For Canadians renewing their adult passport.",
            "version": "2024-01"
        }
    )
    # Ensure it has a PDF template linked (in reality, you'd need to put a file there)
    # pptc_form.pdf_template = "forms/templates/PPTC-153.pdf" 
    # pptc_form.save()
    
    # 2. Create the "Passport Check" Quiz
    quiz, _ = DiagnosticQuiz.objects.get_or_create(
        slug="passport-check",
        defaults={
            "title": "Do you need to renew your passport?",
            "description": "Find out if you are eligible for the simplified renewal process."
        }
    )

    # Question 1: Age
    q1, _ = QuizQuestion.objects.get_or_create(
        quiz=quiz,
        text="Are you 16 years of age or older?",
        defaults={"is_starting_question": True}
    )

    # Question 2: Previous Passport
    q2, _ = QuizQuestion.objects.get_or_create(
        quiz=quiz,
        text="Do you have your previous Canadian passport?"
    )

    # Question 3: Expiry
    q3, _ = QuizQuestion.objects.get_or_create(
        quiz=quiz,
        text="Did your previous passport expire on or after February 1, 2019?"
    )

    # Choices for Q1
    Choice.objects.get_or_create(question=q1, text="Yes", defaults={"next_question": q2})
    Choice.objects.get_or_create(question=q1, text="No", defaults={
        "recommended_form": None # Dead end for now, or link to Child Passport
    })

    # Choices for Q2
    Choice.objects.get_or_create(question=q2, text="Yes", defaults={"next_question": q3})
    Choice.objects.get_or_create(question=q2, text="No", defaults={
         "recommended_form": None # Need to report lost/stolen
    })

    # Choices for Q3
    Choice.objects.get_or_create(question=q3, text="Yes", defaults={
        "recommended_form": pptc_form # Winner!
    })
    Choice.objects.get_or_create(question=q3, text="No", defaults={
        "recommended_form": None # Need General Application
    })

    print("Quiz 'Passport Check' updated.")

if __name__ == "__main__":
    populate_data()
