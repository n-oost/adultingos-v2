# AI Form Analyzer Feature Plan

This plan outlines the implementation of the AI-powered document analysis feature, which allows users to upload documents (images/PDFs) and have them analyzed to auto-fill government forms.

## 1. AI Service (FastAPI)

**Goal:** Create a microservice to handle OCR and document analysis.

-   **Setup:**
    -   Install `fastapi`, `uvicorn`, `python-multipart`.
    -   (Optional for prototype) `pytesseract` and `Pillow` for local OCR.
-   **Endpoints:**
    -   `POST /analyze`: Accepts a file upload.
    -   **Logic:**
        1.  Receive file.
        2.  Perform OCR (Text Extraction).
        3.  (Future) Use LLM to map extracted text to standard field keys (e.g., "SURNAME" -> `last_name`).
        4.  Return structured JSON.

## 2. Backend (Django)

**Goal:** Act as a gateway and orchestrator between the Frontend and AI Service.

-   **New Dependencies:** `httpx` or `requests` (for calling AI service).
-   **API Endpoint:**
    -   `POST /api/forms/analyze-document/`
-   **Service Layer:**
    -   Implement `AIServiceClient` to forward uploads to the FastAPI service.
    -   Handle errors and timeout.
-   **Data Handling:**
    -   Receive JSON from AI Service.
    -   Validate against known `GovernmentForm` fields (optional for now, but good practice).
    -   Return mapped data to Frontend.

## 3. Integration Steps

1.  **Configure AI Service:** Set up `main.py` and `Dockerfile` adjustments if needed.
2.  **Connect Django:** Add `AI_SERVICE_URL` to `backend/.env` and `settings.py`.
3.  **Develop Endpoints:** Implement the communication flow.

## 4. Task List

1.  [ ] Setup `ai-service` project structure (main.py, dependencies).
2.  [ ] Implement `POST /analyze` in `ai-service` (Mock or Basic OCR).
3.  [ ] Add `AI_SERVICE_URL` to Django settings.
4.  [ ] Implement `AIServiceClient` in Django.
5.  [ ] Create Django View `AnalyzeDocumentView`.
6.  [ ] Update `docker-compose.yml` to ensure `ai-service` is running and accessible.
