# Gemini CLI Project Context

This document provides essential context and guidelines for the Gemini CLI agent when working on the AdultingOS-V2 project.

## Project Structure

-   **Root Directory:** `/home/noah-small-laptop/AdultingOS-V2/`
-   **Backend:** `backend/`
    -   **Framework:** Django (Python 3.13)
    -   **Virtual Environment:** `backend/venv/`
    -   **Dependencies:** Managed by `backend/requirements.txt`
    -   **Authentication:** Google OAuth 2.0 via `authlib`
    -   **Key Files:** `backend/config/settings.py`, `backend/users/views.py`, `backend/users/urls.py`
    -   **Environment Variables:** Loaded from `backend/.env` (e.g., `GOOGLE_CLIENT_ID`, `GOOGLE_CLIENT_SECRET`, `SECRET_KEY`)
-   **Frontend:** `frontend/`
    -   **Framework:** React (Vite)
    -   **Package Manager:** npm
    -   **Key Files:** `frontend/src/App.jsx`
-   **AI Service:** `ai-service/`
    -   **Framework:** FastAPI (Python 3.11-slim Docker image)
    -   **Dependencies:** Managed by `ai-service/requirements.txt`
    -   **OCR:** Tesseract-OCR (installed in Dockerfile)
    -   **LLM:** Google Gemini 2.5 Flash
-   **Database:** PostgreSQL (`db` service in `docker-compose.yml`)

## Key Commands & Workflows

### Running the Application Locally

1.  **Backend (Django):**
    ```bash
    source backend/venv/bin/activate
    python backend/manage.py runserver
    ```
2.  **Frontend (React/Vite):**
    ```bash
    cd frontend
    npm run dev
    ```
3.  **AI Service (FastAPI):**
    Best run via Docker Compose due to dependencies.
    ```bash
    docker-compose up ai-service
    ```

### Environment Setup

-   **Python Dependencies:** Install using `pip install -r backend/requirements.txt` within the `backend/venv` virtual environment.
-   **Node Dependencies:** Install using `npm install` within the `frontend/` directory.
-   **Google OAuth Credentials:** Ensure `GOOGLE_CLIENT_ID` and `GOOGLE_CLIENT_SECRET` are set in `backend/.env`.
    -   **Authorized Javascript Origins:** `http://localhost:8000`, `http://localhost:5173`
    -   **Authorized Redirect URIs:** `http://localhost:8000/auth/callback/`

### OAuth 2.0 Implementation Details

-   The backend handles the OAuth flow, redirecting users to Google and processing the callback.
-   User information is stored in the Django session upon successful authentication.
-   CORS is configured to allow communication between the frontend (port 5173) and backend (port 8000).

## Recent Architecture Updates (Dec 2025)

-   **Smart Form Filler:** The project now includes a document analysis feature (`frontend/src/components/DocumentAnalyzer.jsx`) that uses the AI Service to extract data from uploaded PDFs/Images and map them to user profile fields.
-   **AI Service Stability:** The `ai-service` Docker configuration was updated to remove the `--reload` flag to prevent crash loops and ensure `tesseract-ocr` is properly installed. `python-dotenv` was removed to simplify dependency management in Docker.
-   **Data Validation:** The backend (`backend/users/serializers.py`) enforces strict `YYYY-MM-DD` date formatting. The AI Service prompt was updated to normalize dates to this format automatically.
-   **Frontend Error Handling:** `UserProfile.jsx` and `DocumentAnalyzer.jsx` now parse and display specific validation errors from the backend instead of generic messages.
-   **Styling:** Fixed a "white text on white background" issue in `DocumentAnalyzer.jsx` by overriding global dark mode styles.
-   **Quiz Feature (Sprint 1 Complete):** Implemented the backend models, API endpoints, and frontend UI for a diagnostic quiz. A sample "Passport Check" quiz is seeded. The home page now dynamically switches between a simple login screen (if not authenticated) and a dashboard with quick access to Assistant, Quiz, and Profile (if authenticated).
-   **Form Population:** Attempted to automatically download forms from Service Canada, but due to dynamic web content, this was not feasible. A placeholder `forms/PPTC-153.pdf` was manually added to demonstrate form handling.

## Behavioral Guidelines for Gemini

-   When working with the backend, always ensure commands are executed within the `backend/venv` virtual environment.
-   Prioritize using existing project structures and conventions.
-   For Python, assume Django unless specified otherwise. For frontend, assume React/Vite.
-   Always remind the user about necessary environment variables (e.g., Google OAuth keys) and their configuration steps if relevant to the task.
