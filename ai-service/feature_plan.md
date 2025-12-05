# AI Form Filler Feature Plan

**Goal:** Transform the current "OCR Reader" into an intelligent "Form Filler" that maps extracted text to specific government form fields using an LLM.

## 1. Data Sources & Inputs
*   **User Upload:** Images (PNG/JPG) or PDFs (e.g., T4 slip, Passport, Driver's License).
*   **Context (Schema):** The specific `GovernmentForm` structure (Questions and their identifiers) that needs to be filled.
    *   *Why:* The AI needs to know *what* it's looking for (e.g., "Extract 'Surname' and map it to `question_12`").

## 2. Model & Technology
*   **OCR Engine:** `pytesseract` (Images) / `pypdf` (Text PDFs) - *Already implemented.*
*   **LLM (The "Brain"):** **Gemini 1.5 Flash** (via Google Gen AI API).
    *   *Reason:* Fast, cost-effective, and excellent at "JSON Extraction" tasks.
    *   *Prompt Strategy:* "Here is the text extracted from a document. Here is a list of target fields (JSON schema). Map the text to these fields. Return ONLY JSON."

## 3. Architecture Changes

### A. AI Service (`ai-service/`)
*   **New Dependency:** `google-generativeai`.
*   **Update `/analyze` Endpoint:**
    *   **Input:** File *AND* `form_schema` (JSON string).
    *   **Logic:**
        1.  Extract raw text (OCR/PDF Read).
        2.  Construct Prompt: `Text` + `Schema` -> `LLM`.
        3.  **Post-Process:** Validate LLM output against schema keys.
    *   **Output:** JSON Object `{ "field_id": "extracted_value" }`.

### B. Backend (`backend/`)
*   **Update `AIServiceClient`:** Modify `analyze_document` to accept and send `form_schema`.
*   **Update `AnalyzeDocumentView`:** Receive `form_id` from frontend, fetch the `GovernmentForm` schema, and pass it to the client.

### C. Frontend (`frontend/`)
*   **Workflow Update:** User selects a form -> Uploads Document -> System sends (File + Form ID) -> Pre-fills inputs.

## 4. Evaluation Metrics
*   **Field Mapping Accuracy:** % of fields correctly filled vs. manual correction.
*   **Hallucination Rate:** % of fields filled with non-existent data.
*   **Latency:** End-to-end time (target < 5s).

## 5. Deployment Strategy
*   **Secrets:** Securely manage API Keys (`GOOGLE_API_KEY`).
*   **Rate Limiting:** Ensure we don't hit LLM API limits.
*   **Fallback:** If LLM fails, return raw text for manual copy-paste.
