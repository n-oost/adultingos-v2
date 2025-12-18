import os
import shutil
import django
import sys
import logging

# Setup Django Environment
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.conf import settings
from forms.models import GovernmentForm

# Configuration
SOURCE_FORMS_DIR = os.path.abspath(os.path.join(settings.BASE_DIR, '../forms/ontario'))
DEST_TEMPLATES_DIR = os.path.join(settings.MEDIA_ROOT, 'forms/templates')

# Setup Logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.StreamHandler(sys.stdout)]
)
logger = logging.getLogger("LinkPDFs")

def link_pdfs():
    if not os.path.exists(SOURCE_FORMS_DIR):
        logger.error(f"Source directory not found: {SOURCE_FORMS_DIR}")
        return

    if not os.path.exists(DEST_TEMPLATES_DIR):
        os.makedirs(DEST_TEMPLATES_DIR)
        logger.info(f"Created destination directory: {DEST_TEMPLATES_DIR}")

    # Get all forms without a template or needing verification
    forms = GovernmentForm.objects.all()
    logger.info(f"Checking {forms.count()} forms for PDF templates...")

    linked_count = 0
    missing_count = 0

    # Build a map of potential filenames to handle case sensitivity and slight variations if needed
    # For now, simplistic matching
    source_files = {f.lower(): f for f in os.listdir(SOURCE_FORMS_DIR) if f.lower().endswith('.pdf')}

    for form in forms:
        # Expected filenames
        # 1. Exact match with .pdf
        # 2. Lowercase match
        # 3. Handle truncated form_ids from the population script (it truncated to 50 chars)
        
        # The form_id in DB might be clean, e.g., "0001f". filename is "0001f.pdf"
        
        # Clean form_id to match filename convention (remove version info if it was appended in population script? 
        # Actually populate script used: form_id = data.get('FormID') OR filename base.
        # Ideally, we should matched against the original filename base.
        
        # Let's search for fuzzy matches.
        
        candidate_name = None
        
        # Strategy 1: Exact match of form_id + .pdf
        potential_name = f"{form.form_id}.pdf".lower()
        if potential_name in source_files:
            candidate_name = source_files[potential_name]
        
        # Strategy 2: If form_id has spaces/brackets, maybe the file didn't. 
        # But wait, the population script prioritized extracting FormID from text, which might be "RCP-14C-E (2014/06)".
        # The file system name is likely simpler, e.g., "rcp-14c-e.pdf".
        
        if not candidate_name:
            # Try to match start of string
            clean_id = form.form_id.split('(')[0].strip().lower()
            if f"{clean_id}.pdf" in source_files:
                candidate_name = source_files[f"{clean_id}.pdf"]
        
        if candidate_name:
            source_path = os.path.join(SOURCE_FORMS_DIR, candidate_name)
            dest_filename = candidate_name
            dest_path = os.path.join(DEST_TEMPLATES_DIR, dest_filename)
            
            # Copy file
            try:
                shutil.copy2(source_path, dest_path)
                
                # Update DB field
                # Field value should be relative to MEDIA_ROOT
                form.pdf_template = f"forms/templates/{dest_filename}"
                form.save()
                linked_count += 1
                # logger.info(f"Linked {form.form_id} -> {dest_filename}")
            except Exception as e:
                logger.error(f"Failed to copy/link {candidate_name}: {e}")
        else:
            # logger.warning(f"No PDF found for {form.form_id}")
            missing_count += 1

    logger.info(f"Linking Complete. Linked: {linked_count} | Missing: {missing_count}")

if __name__ == "__main__":
    link_pdfs()
