from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import pytesseract
from PIL import Image
import io
from pypdf import PdfReader

app = FastAPI(title="AdultingOS AI Service")

class AnalysisResult(BaseModel):
    text: str
    # In the future, this will contain mapped fields

@app.get("/")
async def root():
    return {"message": "AI Service is running"}

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_document(file: UploadFile = File(...)):
    content_type = file.content_type
    
    if content_type not in ["application/pdf", "image/png", "image/jpeg", "image/jpg"]:
         # Fallback check if content_type is missing or generic
        if not content_type.startswith('image/') and content_type != 'application/pdf':
             raise HTTPException(status_code=400, detail=f"Invalid file type: {content_type}. Please upload an image or PDF.")
    
    try:
        contents = await file.read()
        file_stream = io.BytesIO(contents)

        text = ""

        if content_type == "application/pdf":
            try:
                reader = PdfReader(file_stream)
                for page in reader.pages:
                    text += page.extract_text() + "\n"
            except Exception as e:
                # If pypdf fails, we might want to try OCR (future improvement)
                raise HTTPException(status_code=400, detail=f"Could not read PDF: {str(e)}")
        else:
            # Image processing
            image = Image.open(file_stream)
            text = pytesseract.image_to_string(image)
        
        return AnalysisResult(text=text.strip())

    except Exception as e:
        print(f"Error analyzing file: {e}") # Log to stdout for docker logs
        raise HTTPException(status_code=500, detail=str(e))