from fastapi import FastAPI, UploadFile, File, HTTPException, Form
from pydantic import BaseModel
import pytesseract
from PIL import Image
import io
from pypdf import PdfReader
import os
import json
from utils import get_gemini_model, generate_llm_prompt, call_gemini_api

app = FastAPI(title="AdultingOS AI Service")

# Initialize Gemini model once
try:
    gemini_model = get_gemini_model()
except ValueError as e:
    print(f"Failed to initialize Gemini model: {e}")
    gemini_model = None 

class AnalysisResult(BaseModel):
    summary: str
    fields: list
    raw_text: str = ""

@app.get("/")
async def root():
    return {"message": "AI Service is running"}

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_document(
    file: UploadFile = File(...)
):
    content_type = file.content_type
    
    if content_type not in ["application/pdf", "image/png", "image/jpeg", "image/jpg"]:
        if not content_type.startswith('image/') and content_type != 'application/pdf':
            raise HTTPException(status_code=400, detail=f"Invalid file type: {content_type}. Please upload an image or PDF.")
    
    if not gemini_model:
        raise HTTPException(status_code=500, detail="AI Service not configured: GOOGLE_API_KEY is missing.")

    try:
        contents = await file.read()
        file_stream = io.BytesIO(contents)

        raw_text = ""
        pdf_fields = []
        image_for_gemini = None

        if content_type == "application/pdf":
            try:
                reader = PdfReader(file_stream)
                for page in reader.pages:
                    raw_text += page.extract_text() + "\n"
                
                # Extract form fields if available
                fields_dict = reader.get_fields()
                if fields_dict:
                    pdf_fields = list(fields_dict.keys())

            except Exception as e:
                raise HTTPException(status_code=400, detail=f"Could not read PDF: {str(e)}")
        else:
            image = Image.open(file_stream)
            image_for_gemini = image
            try:
                raw_text = pytesseract.image_to_string(image)
            except Exception as e:
                print(f"Tesseract OCR failed or not installed: {e}. Falling back to Gemini Vision.")
                raw_text = "[OCR skipped. Relying on Gemini Vision Analysis]"
        
        # Construct LLM prompt using utils (Pass extracted PDF fields if any)
        prompt = generate_llm_prompt(raw_text, pdf_fields)
        
        # Call Gemini API using utils
        ai_response = call_gemini_api(gemini_model, prompt, image=image_for_gemini)

        return AnalysisResult(
            summary=ai_response.get("summary", "No summary available."),
            fields=ai_response.get("fields", []),
            raw_text=raw_text.strip()
        )

    except Exception as e:
        print(f"Error analyzing file: {e}")
        raise HTTPException(status_code=500, detail=str(e))