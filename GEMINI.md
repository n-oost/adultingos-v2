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
    -   **Framework:** FastAPI (implied by `docker-compose.yml`)
    -   **Dependencies:** Managed by `ai-service/requirements.txt` (currently empty)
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

## Behavioral Guidelines for Gemini

-   When working with the backend, always ensure commands are executed within the `backend/venv` virtual environment.
-   Prioritize using existing project structures and conventions.
-   For Python, assume Django unless specified otherwise. For frontend, assume React/Vite.
-   Always remind the user about necessary environment variables (e.g., Google OAuth keys) and their configuration steps if relevant to the task.
