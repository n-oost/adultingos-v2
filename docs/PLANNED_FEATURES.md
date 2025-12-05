# AdultingOS-V2 Planned Features

This document outlines the planned features for the AdultingOS-V2 project, including their descriptions, priority, current status, and acceptance criteria.

## Feature List

### Feature: User Authentication
-   **Description:** Secure login and signup process for users.
-   **Priority:** High
-   **Status:** Not Started
-   **Acceptance Criteria:**
    -   User can register with email/password.
    -   User can log in with valid credentials.
    -   User cannot log in with invalid credentials.

### Feature: Guided Workflows
-   **Description:** Step-by-step, wizard-like form completion experience.
-   **Priority:** High
-   **Status:** Not Started
-   **Acceptance Criteria:**
    -   User progresses one question at a time.
    -   UI updates dynamically based on user input.
    -   User can navigate back/forward through questions.
    -   Workflow state is saved automatically.

### Feature: Plain Language
-   **Description:** Simplification of complex government jargon and terms.
-   **Priority:** High
-   **Status:** Not Started
-   **Acceptance Criteria:**
    -   Tooltips or inline explanations clarify complex terms.
    -   A comprehensive glossary of terms is available.

### Feature: Document Upload
-   **Description:** Allows users to upload documents for OCR and auto-filling of forms.
-   **Priority:** High
-   **Status:** Not Started
-   **Acceptance Criteria:**
    -   User can upload PDF or image files.
    -   OCR accurately extracts text from uploaded documents.
    -   Extracted data populates relevant form fields.

### Feature: Real-time Validation
-   **Description:** Provides immediate feedback on user input for error checking.
-   **Priority:** High
-   **Status:** Not Started
-   **Acceptance Criteria:**
    -   Fields validate on blur (when the user moves focus away from a field).
    -   Error messages are clear, concise, and actionable.

### Feature: PDF Form Mapping
-   **Description:** Maps user-provided data to official government PDF forms for download.
-   **Priority:** High
-   **Status:** Not Started
-   **Acceptance Criteria:**
    -   User can download a pre-filled official PDF form.
    -   User input data maps correctly to the corresponding fields in the official PDF.

### Feature: Benefit & Resource Quiz
-   **Description:** A dynamic, question-branching quiz that generates user profiles to match them with tax benefits and government resources.
-   **Priority:** Low
-   **Status:** On Hold
-   **Acceptance Criteria:**
    -   **Profile Generation:** Dynamically generate user profiles based on input.
    -   **Benefit Matching:** Map profiles to relevant tax benefits.
    -   **Resource Identification:** Link profiles to necessary government resources.
    -   **Dynamic Branching:** Adapt question flow based on user answers.
    -   **Data Persistence:** Store user profiles securely.
    -   **UI/UX:** Intuitive, step-by-step interface with clear display of results.
    -   **Validation:** Real-time input validation.
    -   **Accessibility:** WCAG 2.1 AA compliance.
    -   **Security:** PII is protected.
    -   **Scalability & Management:** Accommodate growing database; Admin interface for managing benefits/resources.
    -   **Reporting:** Track quiz completion rates.