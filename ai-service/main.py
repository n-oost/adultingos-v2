from fastapi import FastAPI, UploadFile, File, HTTPException
from pydantic import BaseModel
import pytesseract
from PIL import Image
import io

app = FastAPI(title="AdultingOS AI Service")

class AnalysisResult(BaseModel):
    text: str
    # In the future, this will contain mapped fields

@app.get("/")
async def root():
    return {"message": "AI Service is running"}

@app.post("/analyze", response_model=AnalysisResult)
async def analyze_document(file: UploadFile = File(...)):
    if not file.content_type.startswith('image/'):
        raise HTTPException(status_code=400, detail="Invalid file type. Please upload an image.")
    
    try:
        contents = await file.read()
        image = Image.open(io.BytesIO(contents))
        
        # Perform OCR
        text = pytesseract.image_to_string(image)
        
        return AnalysisResult(text=text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
