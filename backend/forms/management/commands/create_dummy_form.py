from django.core.management.base import BaseCommand
from forms.models import GovernmentForm, Section, Question

class Command(BaseCommand):
    help = 'Creates a dummy GovernmentForm with sections and questions for testing the guided workflow.'

    def handle(self, *args, **options):
        self.stdout.write(self.style.NOTICE("Creating dummy form..."))

        # Create GovernmentForm
        form, created = GovernmentForm.objects.get_or_create(
            form_id="TEST001",
            defaults={
                "title": "Dummy Application Form",
                "description": "A simple form to test guided workflow and AI integration.",
                "version": "1.0",
                # pdf_template would be a FileField, can be null for this dummy
            }
        )
        if created:
            self.stdout.write(self.style.SUCCESS(f"Created new form: {form.title} ({form.form_id})"))
        else:
            self.stdout.write(self.style.WARNING(f"Form '{form.form_id}' already exists. Updating sections/questions."))
            # Clear existing sections if form already exists to avoid duplicates
            form.sections.all().delete()
            

        # Create Section 1: Personal Information
        section1, _ = Section.objects.get_or_create(
            form=form,
            title="Personal Information",
            order=0,
            defaults={"description": "Your basic personal details."}
        )
        Question.objects.get_or_create(section=section1, identifier="first_name", text="What is your first name?", field_type="text", order=0)
        Question.objects.get_or_create(section=section1, identifier="last_name", text="What is your last name?", field_type="text", order=1)
        Question.objects.get_or_create(section=section1, identifier="date_of_birth", text="What is your date of birth?", field_type="date", order=2)
        Question.objects.get_or_create(section=section1, identifier="email", text="What is your email address?", field_type="text", order=3)
        self.stdout.write(self.style.SUCCESS(f"Created Section: {section1.title}"))

        # Create Section 2: Address Details
        section2, _ = Section.objects.get_or_create(
            form=form,
            title="Address Details",
            order=1,
            defaults={"description": "Your current residential address."}
        )
        Question.objects.get_or_create(section=section2, identifier="address", text="What is your street address?", field_type="text", order=0)
        Question.objects.get_or_create(section=section2, identifier="city", text="What city do you live in?", field_type="text", order=1)
        Question.objects.get_or_create(section=section2, identifier="province", text="What province/state do you live in?", field_type="text", order=2)
        Question.objects.get_or_create(section=section2, identifier="postal_code", text="What is your postal code?", field_type="text", order=3)
        self.stdout.write(self.style.SUCCESS(f"Created Section: {section2.title}"))

        # Create Section 3: Contact Details
        section3, _ = Section.objects.get_or_create(
            form=form,
            title="Contact Details",
            order=2,
            defaults={"description": "Additional contact information."}
        )
        Question.objects.get_or_create(section=section3, identifier="phone_number", text="What is your phone number?", field_type="text", order=0)
        self.stdout.write(self.style.SUCCESS(f"Created Section: {section3.title}"))
        
        self.stdout.write(self.style.SUCCESS("Dummy form creation complete."))
