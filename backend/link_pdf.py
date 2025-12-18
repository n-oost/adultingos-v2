import os
import django
import sys

sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from forms.models import GovernmentForm

def link_pdf():
    try:
        form = GovernmentForm.objects.get(form_id="PPTC-153")
        # FieldFile needs a path relative to MEDIA_ROOT
        form.pdf_template = "forms/templates/PPTC-153.pdf"
        form.save()
        print(f"Linked PDF to {form.form_id}")
    except GovernmentForm.DoesNotExist:
        print("Form PPTC-153 not found.")

if __name__ == "__main__":
    link_pdf()
