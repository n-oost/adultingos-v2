from django.core.management.base import BaseCommand
from forms.models import GovernmentForm
from quizzes.models import DiagnosticQuiz, Question, Choice

class Command(BaseCommand):
    help = 'Seeds the database with a basic Passport Assessment Quiz'

    def handle(self, *args, **options):
        # 1. Create Government Form
        passport_form, _ = GovernmentForm.objects.get_or_create(
            form_id="PPTC-153",
            defaults={
                "title": "Adult General Passport Application",
                "description": "For Canadians 16 years of age or over applying for a passport.",
                "version": "2024-01"
            }
        )
        self.stdout.write(f"Form: {passport_form}")

        # 2. Create Quiz
        quiz, _ = DiagnosticQuiz.objects.get_or_create(
            slug="passport-check",
            defaults={
                "title": "Do I need a Passport?",
                "description": "Quick check to see which form you need."
            }
        )
        
        # Clear old questions if re-running
        quiz.questions.all().delete()

        # 3. Create Questions (Reverse order is sometimes easier, but let's do forward)
        q1 = Question.objects.create(quiz=quiz, text="Are you a Canadian Citizen?", is_starting_question=True)
        q2 = Question.objects.create(quiz=quiz, text="Are you 16 years of age or older?")
        q3 = Question.objects.create(quiz=quiz, text="Do you currently have a valid Canadian passport?")
        
        # 4. Create Choices & Logic
        
        # Q1: Citizen?
        Choice.objects.create(question=q1, text="Yes", next_question=q2)
        Choice.objects.create(question=q1, text="No") # Dead end for now (or recommend Citizenship form later)

        # Q2: Age > 16?
        Choice.objects.create(question=q2, text="Yes", next_question=q3)
        Choice.objects.create(question=q2, text="No") # Recommend Child form later

        # Q3: Have Passport?
        Choice.objects.create(question=q3, text="No (Never had one)", recommended_form=passport_form)
        Choice.objects.create(question=q3, text="Yes (It's valid)") # No form needed
        Choice.objects.create(question=q3, text="Yes (But it's expired)", recommended_form=passport_form) # Simplification: Renewal is different form usually, but sticking to General for demo

        self.stdout.write(self.style.SUCCESS("Successfully seeded Passport Quiz"))
