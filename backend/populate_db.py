import os
import django
import sys

# Setup Django Environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from forms.models import GovernmentForm, Section, Question

def populate_pptc_153():
    print("Populating PPTC-153 (Adult Passport Renewal)...")

    # 1. Create Form
    form, created = GovernmentForm.objects.get_or_create(
        form_id="PPTC-153",
        defaults={
            "title": "Adult Simplified Renewal Passport Application",
            "description": "For Canadians renewing their adult passport. Must be 16 years of age or older.",
            "version": "2024-01"
        }
    )
    if created:
        print(f"Created Form: {form}")
    else:
        print(f"Form {form} already exists.")

    # 2. Section 1: Personal Information
    sec_personal, _ = Section.objects.get_or_create(
        form=form,
        order=1,
        defaults={
            "title": "Personal Information",
            "description": "Details about you, the applicant."
        }
    )

    questions_personal = [
        {"id": "surname", "text": "Surname (Last Name)", "type": "text", "help": "As it appears on your current passport."},
        {"id": "given_names", "text": "Given Names (First Name)", "type": "text", "help": "As they appear on your current passport."},
        {"id": "dob", "text": "Date of Birth", "type": "date", "help": "YYYY-MM-DD"},
        {"id": "pob_city", "text": "City of Birth", "type": "text", "help": ""},
        {"id": "pob_country", "text": "Country of Birth", "type": "text", "help": ""},
    ]

    for idx, q_data in enumerate(questions_personal):
        Question.objects.get_or_create(
            section=sec_personal,
            identifier=q_data["id"],
            defaults={
                "text": q_data["text"],
                "field_type": q_data["type"],
                "help_text": q_data["help"],
                "order": idx + 1
            }
        )

    # 3. Section 2: Contact Information
    sec_contact, _ = Section.objects.get_or_create(
        form=form,
        order=2,
        defaults={
            "title": "Contact Information",
            "description": "Where can we reach you?"
        }
    )

    questions_contact = [
        {"id": "current_address", "text": "Current Home Address", "type": "text", "help": "Street, Apt, Unit"},
        {"id": "city", "text": "City", "type": "text", "help": ""},
        {"id": "province", "text": "Province/Territory", "type": "text", "help": ""},
        {"id": "postal_code", "text": "Postal Code", "type": "text", "help": ""},
        {"id": "phone_day", "text": "Daytime Telephone", "type": "text", "help": "555-555-5555"},
        {"id": "email", "text": "Email Address", "type": "text", "help": ""},
    ]

    for idx, q_data in enumerate(questions_contact):
        Question.objects.get_or_create(
            section=sec_contact,
            identifier=q_data["id"],
            defaults={
                "text": q_data["text"],
                "field_type": q_data["type"],
                "help_text": q_data["help"],
                "order": idx + 1
            }
        )
    
    # 4. Section 3: Previous Passport
    sec_prev, _ = Section.objects.get_or_create(
        form=form,
        order=3,
        defaults={
            "title": "Previous Passport",
            "description": "Details of the passport you are renewing."
        }
    )
    
    questions_prev = [
        {"id": "prev_passport_no", "text": "Previous Passport Number", "type": "text", "help": "Found on the top right of your bio page."},
        {"id": "date_of_issue", "text": "Date of Issue", "type": "date", "help": "YYYY-MM-DD"},
        {"id": "date_of_expiry", "text": "Date of Expiry", "type": "date", "help": "YYYY-MM-DD"},
    ]

    for idx, q_data in enumerate(questions_prev):
        Question.objects.get_or_create(
            section=sec_prev,
            identifier=q_data["id"],
            defaults={
                "text": q_data["text"],
                "field_type": q_data["type"],
                "help_text": q_data["help"],
                "order": idx + 1
            }
        )

    print("Successfully populated PPTC-153 structure.")

if __name__ == "__main__":
    populate_pptc_153()
