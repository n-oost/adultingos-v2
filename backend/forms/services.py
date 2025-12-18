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
            response = requests.post(url, files=files, timeout=120)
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

        fields = reader.get_fields()
        # Check if the PDF has a form structure before attempting to fill
        if fields is None:
             raise ValueError("The provided PDF does not contain fillable form fields or its form structure is invalid.")
        
        # --- Heuristic Mapping Logic ---
        # Map normalized leaf names to full PDF field names
        # e.g., 'lastname' -> 'form1[0].page1[0].body[0].#subform[2].personalInfo[0].lastName[0]'
        
        field_map = {}
        
        for full_key in fields.keys():
            # Extract leaf name (handle XFA style dot notation and index notation)
            # Remove [0] indices for cleaner matching name
            clean_key = full_key.split('.')[-1].split('[')[0] 
            norm_key = clean_key.lower().replace('_', '').replace(' ', '')
            
            # Store primary match
            field_map[norm_key] = full_key
            
            # Add implicit synonyms based on common naming
            if norm_key == 'lastname': field_map['surname'] = full_key
            if norm_key == 'firstname': field_map['givenname'] = full_key
            if norm_key == 'firstname': field_map['givennames'] = full_key
            if norm_key == 'postalcode': field_map['zip'] = full_key
            if norm_key == 'postalcode': field_map['zipcode'] = full_key
            if norm_key == 'telephoneno': field_map['phone'] = full_key
            if norm_key == 'telephoneno': field_map['phonenumber'] = full_key
            if norm_key == 'dob': field_map['dateofbirth'] = full_key
            if norm_key == 'birthdate': field_map['dateofbirth'] = full_key

        mapped_data = {}
        for input_key, value in field_data.items():
            norm_input = input_key.lower().replace('_', '').replace(' ', '')
            
            # 1. Try exact match (rare for XFA)
            if input_key in fields:
                mapped_data[input_key] = value
            # 2. Try mapped match
            elif norm_input in field_map:
                pdf_target = field_map[norm_input]
                mapped_data[pdf_target] = value
            # 3. Debug/Fallback
            # else:
            #    print(f"Unmapped input: {input_key} (Norm: {norm_input})")

        # Use clone_reader_document_root to preserve the exact structure including AcroForm
        writer.clone_reader_document_root(reader)

        # Update fields on all pages
        for page in writer.pages:
            writer.update_page_form_field_values(page, mapped_data)

        output_stream = io.BytesIO()
        writer.write(output_stream)
        return output_stream.getvalue()
    except Exception as e:
        # Re-raise explicit ValueErrors, wrap others
        if isinstance(e, ValueError):
            raise e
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