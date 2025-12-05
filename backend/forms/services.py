import io
import requests
import json
from django.conf import settings
from pypdf import PdfReader, PdfWriter
from django.core.files.storage import default_storage
from .models import UserSubmission, PDFFieldMapping

class AIServiceClient:
    """
    Client for interacting with the AI Microservice.
    """
    def __init__(self):
        self.base_url = settings.AI_SERVICE_URL

    def analyze_document(self, file_obj) -> dict:
        """
        Sends a file to the AI service for OCR and analysis.
        Returns the JSON response from the service.
        """
        url = f"{self.base_url}/analyze"
        
        files = {'file': (file_obj.name, file_obj, file_obj.content_type)}
        
        try:
            response = requests.post(url, files=files, timeout=60)
            response.raise_for_status()
            return response.json()
        except requests.RequestException as e:
            raise Exception(f"AI Service Error: {str(e)}")

def fill_pdf_document(file_obj, field_data: dict) -> bytes:
    """
    Fills a provided PDF file object with the given field data.
    Returns the filled PDF as bytes.
    """
    try:
        reader = PdfReader(file_obj)
        writer = PdfWriter()
        
        writer.append_pages_from_reader(reader)
        # Ensure root dictionary (including AcroForm) is preserved
        writer.clone_reader_document_root(reader)

        # Check if the PDF has a form structure before attempting to fill
        if "/AcroForm" in writer.root_object:
            for page in writer.pages:
                writer.update_page_form_field_values(page, field_data)
        else:
            # If no AcroForm, we can't fill it using standard methods.
            # We return the PDF as-is (or with whatever pages were copied).
            # In a real app, we might want to raise a specific warning or try text overlay.
            pass

        output_stream = io.BytesIO()
        writer.write(output_stream)
        return output_stream.getvalue()
    except Exception as e:
        raise Exception(f"Failed to fill PDF: {str(e)}")

def generate_pdf(submission: UserSubmission) -> bytes:
    """
    Generates a filled PDF for the given submission.
    Returns the PDF content as bytes.
    """
    form = submission.form
    data = submission.data
    
    if not form.pdf_template:
        raise ValueError("No PDF template found for this form.")

    # Load the template
    template_path = form.pdf_template.path
    reader = PdfReader(template_path)
    writer = PdfWriter()

    # Map question answers to PDF fields
    mappings = PDFFieldMapping.objects.filter(form=form)
    field_data = {}

    for mapping in mappings:
        question_id = mapping.question.identifier
        pdf_field = mapping.pdf_field_name
        
        # Get the user's answer
        answer = data.get(question_id)
        
        if answer is not None:
            # TODO: Apply transformation rules here based on mapping.transformation_rule
            # e.g., converting "2023-10-25" to "2023/10/25"
            
            # Convert booleans to checkboxes (usually 'Yes', 'On', or specific export values)
            if isinstance(answer, bool):
                answer = '/Yes' if answer else '/Off' # Simplified, depends on specific PDF

            field_data[pdf_field] = str(answer)

    # Copy pages and fill fields
    writer.append_pages_from_reader(reader)
    writer.update_page_form_field_values(writer.pages[0], field_data) # Assuming single page or fields on first page for prototype

    # Handle multi-page forms (iterate all pages if needed)
    # for page in writer.pages:
    #    writer.update_page_form_field_values(page, field_data)

    output_stream = io.BytesIO()
    writer.write(output_stream)
    return output_stream.getvalue()