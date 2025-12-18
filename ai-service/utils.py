import google.generativeai as genai
import os
import json
from dateutil import parser # New import

# Configure Gemini API
def configure_gemini():
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key:
        raise ValueError("GOOGLE_API_KEY environment variable not set for Gemini API.")
    genai.configure(api_key=api_key)

def get_gemini_model():
    # Configure and return the Gemini model
    configure_gemini()
    
    # Debug: List available models
    print("--- Listing Available Gemini Models ---")
    try:
        for m in genai.list_models():
            if 'generateContent' in m.supported_generation_methods:
                print(f"Model: {m.name}")
    except Exception as e:
        print(f"Error listing models: {e}")
    print("---------------------------------------")

    return genai.GenerativeModel('models/gemini-2.5-flash')

def generate_llm_prompt(raw_text: str, pdf_form_fields: list = None) -> str:
    """
    Constructs the prompt for the LLM to summarize the document and extract fillable fields.
    If pdf_form_fields are provided, asks the LLM to map data to those specific keys.
    """
    
    base_prompt = f"""
You are an AI assistant helping a user fill out a government form or document.
Analyze the provided text extracted from a document.

Your tasks are:
1.  **Summarize**: Provide a concise, plain-language summary of what this document is and what it is used for (max 2 sentences).
"""

    if pdf_form_fields:
        field_list_str = json.dumps(pdf_form_fields, indent=2)
        prompt = base_prompt + f"""
2.  **Map Fields**: The document contains specific interactive form fields. Map the content or likely required user input to these fields.
    *   Below is a list of the ACTUAL form field names found in the PDF.
    *   For each relevant field, provide a 'label' (a human-readable name derived from the field name or context) and the 'key' (MUST MATCH the field name from the list exactly).
    *   Do not invent new keys. Only use keys from the provided list.

PDF Form Fields List:
```
{field_list_str}
```

Document Text (Context):
```
{raw_text}
```

**Return ONLY a JSON object** with the following structure:
{{
  "summary": "The summary...",
  "fields": [
    {{ "label": "Given Name", "key": "topmostSubform[0].Page1[0].GivenName[0]" }},
    {{ "label": "Social Insurance Number", "key": "topmostSubform[0].Page1[0].SIN[0]" }},
    ...
  ]
}}
"""
    else:
        prompt = base_prompt + f"""
2.  **Extract Fields & Values**: Identify all the fields or questions that are present in the document and extract their values.
    *   For each field, provide a 'label' (the text on the form/document) and a 'key' (a standardized snake_case key, e.g., 'first_name', 'social_insurance_number').
    *   **Crucially, extract the 'value' associated with that field from the document text.**
    *   **IMPORTANT:** Normalize all dates to **YYYY-MM-DD** format (e.g., convert "01 JAN 1990" to "1990-01-01").

Document Text:
```
{raw_text}
```

**Return ONLY a JSON object** with the following structure:
{{
  "summary": "The summary...",
  "fields": [
    {{ "label": "Full Name", "key": "full_name", "value": "John Doe" }},
    {{ "label": "Date of Birth", "key": "date_of_birth", "value": "1990-01-01" }},
    ...
  ]
}}
"""
    return prompt

def call_gemini_api(model, prompt: str, image=None) -> dict:
    """
    Calls the Gemini API with the constructed prompt and parses the JSON response.
    Can optionally include an image for multimodal analysis.
    Normalizes date formats in the 'fields' array to YYYY-MM-DD.
    """
    try:
        content = [prompt]
        if image:
            content.append(image)
            
        response = model.generate_content(content)
        text = response.text.strip()
        
        # Sanitize response (remove markdown code blocks if present)
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
            
        ai_response = json.loads(text)

        # --- Date Normalization Logic ---
        if 'fields' in ai_response and isinstance(ai_response['fields'], list):
            for field in ai_response['fields']:
                key = field.get('key', '').lower()
                label = field.get('label', '').lower()
                value = field.get('value')

                # Heuristic to identify date fields
                is_date_field = any(keyword in key for keyword in ['date', 'birth', 'dob']) or \
                                any(keyword in label for keyword in ['date', 'birth', 'dob'])

                if is_date_field and value:
                    try:
                        # Attempt to parse the date and reformat to YYYY-MM-DD
                        parsed_date = parser.parse(str(value))
                        field['value'] = parsed_date.strftime('%Y-%m-%d')
                    except (parser.ParserError, TypeError, ValueError):
                        # If parsing fails, keep the original value or log a warning
                        print(f"Warning: Could not parse date value '{value}' for field '{label}'")
                        pass # Keep original value if unparseable
        # --- End Date Normalization Logic ---

        return ai_response
    except json.JSONDecodeError as e:
        print(f"LLM Raw Response: {response.text}")
        raise ValueError(f"LLM did not return valid JSON: {e}")
    except Exception as e:
        raise ValueError(f"Error calling Gemini API: {e}")
