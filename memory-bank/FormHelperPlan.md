### Project: Canadian Government Document Assistant (The "Wizard")

**Goal:** Build a web application that simplifies complex Canadian government forms (IRCC, CRA, Service Canada) into an accessible, conversational, step-by-step experience.

**Core Stack:**
*   **Frontend:** Next.js (React) + Tailwind CSS (or Material UI) for a responsive, accessible interface.
*   **Backend:** Python (FastAPI or Django) or Node.js for handling form logic and PDF mapping.
*   **Data/AI:** OCR (e.g., Tesseract or Cloud Vision) for document scanning; LLM integration for plain-language explanations.
*   **Storage:** Secure local storage or encrypted cloud storage for temporary user data.

**Development Plan:**

1.  **Phase 1: Architecture & Crawler Setup**
    *   Initialize Next.js project structure.
    *   Build the "Knowledge Crawler" using the keyword list defined previously (focusing on `canada.ca` guides and forms).
    *   Create a schema for mapping "Form Fields" (e.g., `IMM5257_Name`) to "Wizard Questions" (e.g., "What is your full name?").

2.  **Phase 2: The "Wizard" UI Framework**
    *   **Component:** `QuestionCard` - Displays one question at a time with a focused input field.
    *   **Component:** `ProgressTracker` - A linear step indicator (e.g., "Step 2 of 5: Eligibility").
    *   **Component:** `ContextHelper` - A slide-out or tooltip component for "Plain Language" definitions.
    *   **Logic:** Implement the state management (Zustand or React Context) to handle conditional navigation (skip logic).

3.  **Phase 3: Document Upload & OCR Integration**
    *   Build a drag-and-drop file upload zone.
    *   Integrate an OCR service to parse uploaded IDs (Driver's License, Passport).
    *   Create the mapping logic: `OCR_Output` -> `Form_State` (Auto-fill the Wizard).

4.  **Phase 4: Form Mapping & Generation**
    *   Develop the engine that takes the JSON state from the Wizard and overlays it onto the official PDF templates.
    *   Implement validation rules (e.g., SIN regex, date formatting) that trigger *before* submission.

5.  **Phase 5: Polish & Accessibility**
    *   Ensure WCAG 2.1 compliance (high contrast, keyboard navigation).
    *   Add "Save & Continue" functionality.
    *   Final testing with sample Canadian forms (e.g., a mock Study Permit application).
