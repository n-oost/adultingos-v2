import os
import json
import glob
import django
import sys
import logging

# Setup Django Environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from forms.models import GovernmentForm
from quizzes.models import DiagnosticQuiz, Question as QuizQuestion, Choice

# Configuration
JSON_DIR = "quizzes/gemini_analyses"
LOG_FILE = "populate_db.log"

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("DBPopulator")

def clean_text(text):
    if not text:
        return ""
    return text.strip()

def populate_from_json():
    json_files = glob.glob(os.path.join(JSON_DIR, "*.json"))
    logger.info(f"Found {len(json_files)} analysis files. Starting population...")

    success_count = 0
    skipped_count = 0

    for json_file in json_files:
        try:
            with open(json_file, 'r') as f:
                data = json.load(f)
            
            # 1. Validation: Skip invalid/error forms
            if not data.get('KeyEligibilityCriteria'):
                # logger.warning(f"Skipping {json_file}: No eligibility criteria (likely XFA/Error).")
                skipped_count += 1
                continue
            
            form_title = data.get('FormTitle', 'Unknown Form')
            if "Adobe Reader" in form_title or "Not a Government Form" in form_title:
                skipped_count += 1
                continue

            form_id = data.get('FormID', os.path.basename(json_file).replace('.json', ''))
            
            # 2. Create Government Form
            gov_form, created = GovernmentForm.objects.get_or_create(
                form_id=clean_text(form_id)[:50], # Truncate to fit field if needed
                defaults={
                    "title": clean_text(form_title)[:200],
                    "description": clean_text(data.get('Purpose', ''))[:500],
                    "version": "2024-01" # Placeholder
                }
            )

            # 3. Create Diagnostic Quiz
            quiz_title = f"Eligibility: {clean_text(form_title)}"
            quiz, created = DiagnosticQuiz.objects.get_or_create(
                slug=f"quiz-{form_id.lower().replace(' ', '-')}"[:50],
                defaults={
                    "title": quiz_title[:200],
                    "description": clean_text(data.get('AssociatedBenefits', ''))[:500]
                }
            )

            # 4. Create Questions (Criteria)
            previous_question = None
            criteria_list = data.get('KeyEligibilityCriteria', [])
            
            # Sort by Priority (High -> Medium -> Low) if possible, but they are lists.
            # Assuming the list order is decent for now.

            for index, criteria in enumerate(criteria_list):
                question_text = clean_text(criteria.get('QuestionForUser', ''))
                if not question_text:
                    continue

                question, q_created = QuizQuestion.objects.get_or_create(
                    quiz=quiz,
                    text=question_text,
                    defaults={
                        "is_starting_question": (index == 0)
                    }
                )

                # Link previous question's "Yes" to this one
                if previous_question:
                    # Update previous 'Yes' choice to point here
                    # Note: This is a simplified linear flow. 
                    # Real logic is complex (AND vs OR). 
                    # For now, we assume ALL criteria must be met (AND logic).
                    yes_choice, _ = Choice.objects.get_or_create(
                        question=previous_question, 
                        text="Yes"
                    )
                    yes_choice.next_question = question
                    yes_choice.save()

                # Create Choices for CURRENT question
                # YES -> Next Question (or Success if last)
                # NO -> Fail (Recommended Form = None)
                
                yes_choice, _ = Choice.objects.get_or_create(question=question, text="Yes")
                no_choice, _ = Choice.objects.get_or_create(question=question, text="No")

                if index == len(criteria_list) - 1:
                    # Last question: Yes = Success (Link to Form)
                    yes_choice.recommended_form = gov_form
                    yes_choice.save()
                
                previous_question = question

            logger.info(f"Imported: {form_id}")
            success_count += 1

        except Exception as e:
            logger.error(f"Error processing {json_file}: {e}")
            skipped_count += 1

    logger.info(f"Population Complete. Imported: {success_count} | Skipped: {skipped_count}")

if __name__ == "__main__":
    populate_from_json()
