import os
import json
from django.core.management.base import BaseCommand
from django.conf import settings
from forms.models import GovernmentForm, Section, Question

class Command(BaseCommand):
    help = 'Ingest processed JSON form analyses into the database.'

    def handle(self, *args, **options):
        # Configuration
        ANALYSIS_DIR = os.path.join(settings.BASE_DIR, 'quizzes/gemini_analyses')
        PDF_DIR = os.path.abspath(os.path.join(settings.BASE_DIR, '../forms/ontario'))
        
        if not os.path.exists(ANALYSIS_DIR):
            self.stdout.write(self.style.ERROR(f"Analysis directory not found: {ANALYSIS_DIR}"))
            return

        json_files = [f for f in os.listdir(ANALYSIS_DIR) if f.endswith('.json')]
        total_files = len(json_files)
        self.stdout.write(f"Found {total_files} JSON files to process.")

        processed_count = 0
        skipped_count = 0

        for filename in json_files:
            file_path = os.path.join(ANALYSIS_DIR, filename)
            form_id = os.path.splitext(filename)[0]

            try:
                with open(file_path, 'r') as f:
                    data = json.load(f)

                # 1. Create GovernmentForm
                # Ensure we have a valid title, fallback to ID if needed
                title = data.get('FormTitle', form_id)
                description = data.get('Purpose', '')
                
                # Check for existing form to avoid duplicates
                form, created = GovernmentForm.objects.get_or_create(
                    form_id=form_id,
                    defaults={
                        'title': title[:255], # Truncate if too long
                        'description': description,
                        'version': '1.0'
                    }
                )

                if not created:
                    # Optional: Update existing form if needed, or just skip
                    # form.title = title
                    # form.save()
                    skipped_count += 1
                    # self.stdout.write(f"Skipping {form_id} (already exists)")
                    continue

                # Link PDF Template if it exists
                pdf_filename = f"{form_id}.pdf"
                pdf_path = os.path.join(PDF_DIR, pdf_filename)
                
                # We need to copy/move the PDF to MEDIA_ROOT for FileField to work properly standardly,
                # or we can reference it if MEDIA_ROOT is set up creatively.
                # For this prototype, we will assume we link to the existing path or copy it.
                # Let's try to copy it to the media folder we set up.
                media_forms_dir = os.path.join(settings.MEDIA_ROOT, 'forms/templates')
                os.makedirs(media_forms_dir, exist_ok=True)
                
                if os.path.exists(pdf_path):
                    import shutil
                    dest_path = os.path.join(media_forms_dir, pdf_filename)
                    shutil.copy2(pdf_path, dest_path)
                    form.pdf_template = f"forms/templates/{pdf_filename}"
                    form.save()

                # 2. Create Default Section (e.g. "Eligibility & Basic Info")
                section, _ = Section.objects.get_or_create(
                    form=form,
                    title="Eligibility & Basic Information",
                    defaults={'order': 1}
                )

                # 3. Create Questions from "KeyEligibilityCriteria"
                # The JSON structure usually has "KeyEligibilityCriteria": [ { "Criterion": "...", "UserFacingQuestion": "..." } ]
                criteria = data.get('KeyEligibilityCriteria', [])
                
                for idx, item in enumerate(criteria):
                    question_text = item.get('UserFacingQuestion')
                    help_text = item.get('Criterion')
                    
                    if question_text:
                        Question.objects.create(
                            section=section,
                            identifier=f"q_{idx+1}",
                            text=question_text,
                            help_text=help_text,
                            field_type='boolean', # Eligibility questions are usually Yes/No
                            order=idx + 1
                        )
                
                # 4. Extract explicit fields if available (ExtractedFields)
                # Some JSONs might have this if we updated the prompt. 
                # If not, we just rely on eligibility for the "Wizard" part for now.
                extracted_fields = data.get('ExtractedFields', [])
                if extracted_fields:
                    # Create a second section for "Form Details"
                    details_section, _ = Section.objects.get_or_create(
                        form=form,
                        title="Form Details",
                        defaults={'order': 2}
                    )
                    
                    for idx, field in enumerate(extracted_fields):
                        q_text = field.get('Label') or field.get('Key')
                        q_id = field.get('Key')
                        
                        if q_text and q_id:
                            Question.objects.create(
                                section=details_section,
                                identifier=q_id,
                                text=q_text,
                                field_type='text', # Default to text
                                order=idx + 1
                            )

                processed_count += 1
                if processed_count % 100 == 0:
                    self.stdout.write(f"Processed {processed_count} forms...")

            except Exception as e:
                self.stdout.write(self.style.ERROR(f"Failed to process {filename}: {e}"))

        self.stdout.write(self.style.SUCCESS(f"Ingestion Complete. Created: {processed_count}, Skipped: {skipped_count}"))
