# Backend Implementation Plan - Canadian Government Document Assistant

Based on the `FormHelperPlan.md`, this plan outlines the architecture and implementation steps for the Django backend and AI service integration.

## 1. Architecture Overview

*   **Core Backend (Django):** Handles user management, form data persistence, business logic, and API endpoints for the frontend.
*   **AI Service (FastAPI):** Handles resource-intensive tasks:
    *   **Crawler:** Scrapes `canada.ca` for guides and form updates.
    *   **OCR:** Processes uploaded documents (IDs, Passports) to extract data.
    *   **LLM:** Generates plain-language explanations.
*   **Database (PostgreSQL):** Stores user data, form schemas, and mappings.
*   **File Storage:** Local (dev) / S3-compatible (prod) for PDF templates and user uploads.

## 2. Phase 1: Core Backend Setup & Data Modeling (Django)

**Goal:** Establish the database structure to support dynamic forms and PDF mapping.

### 2.1 Dependencies
-   `djangorestframework`: For API creation.
-   `drf-spectacular`: For API documentation (Swagger).
-   `pdfrw` or `pypdf`: For PDF manipulation.
-   `celery` + `redis`: For async task management (PDF generation, calling AI service).

### 2.2 Database Schema (`forms` app)
*   **`GovernmentForm`**: Metadata about the official form (e.g., "IMM5257", "Study Permit").
    *   `pdf_template`: FileField.
    *   `version`: String.
*   **`Section`**: Grouping of questions (e.g., "Personal Details", "Employment").
*   **`Question`**: The "Wizard" questions.
    *   `text`: "What is your full name?"
    *   `field_type`: Text, Date, Boolean, Select.
    *   `help_text`: Plain language explanation.
    *   `is_required`: Boolean.
*   **`PDFFieldMapping`**: Maps a `Question` to a specific field ID in the PDF.
*   **`UserSubmission`**: Stores the user's progress.
    *   `user`: ForeignKey.
    *   `form`: ForeignKey.
    *   `data`: JSONField (stores the answers).
    *   `status`: Draft, Completed.

## 3. Phase 2: API Development (Django REST Framework)

**Goal:** Provide endpoints for the frontend to render the wizard and save progress.

*   `GET /api/forms/`: List available forms.
*   `GET /api/forms/{id}/structure/`: Return the nested structure (Sections -> Questions) for the frontend wizard.
*   **Draft Saving:**
    *   `POST /api/submissions/`: Create a new submission.
    *   `PATCH /api/submissions/{id}/`: Auto-save answers (partial updates).
*   **PDF Generation:**
    *   `POST /api/submissions/{id}/generate/`: Merges stored JSON data into the PDF template using `PDFFieldMapping`. Returns a downloadable URL.

## 4. Phase 3: AI Service & Crawler (FastAPI + Celery)

**Goal:** Automate knowledge gathering and document processing.

### 4.1 The "Knowledge Crawler"
*   **Target:** `canada.ca` guides and PDF forms.
*   **Output:** Structured JSON to populate the `Question` and `help_text` fields in Django.
*   **Implementation:**
    *   Python script using `beautifulsoup4` or `playwright`.
    *   LLM processing (Gemini/OpenAI) to convert "Legalese" guide text into "Plain Language" `help_text`.

### 4.2 OCR Integration
*   **Endpoint:** `POST /api/ocr/scan/`.
*   **Flow:**
    1.  Frontend uploads image to Django.
    2.  Django passes file to AI Service.
    3.  AI Service runs OCR (Tesseract/Cloud Vision).
    4.  AI Service maps text (e.g., "Surname") to our `Question` keys.
    5.  Returns JSON to frontend to auto-fill the form.

## 5. Phase 4: Security & Compliance

*   **Data Encryption:** Ensure `UserSubmission.data` containing PII is encrypted at rest (using `django-fernet-fields` or PostgreSQL pgcrypto).
*   **Retention Policy:** Auto-delete user uploads after session completion.

## 6. Execution Roadmap (Next Steps)

1.  **Initialize Apps:** Create `forms` and `documents` apps in Django.
2.  **Install DRF:** Configure REST Framework.
3.  **Define Models:** Implement the Schema defined in Phase 1.
4.  **Build Form Ingestion:** Create a management command to load the first form (e.g., IMM5257) manually or via a basic crawler script.
