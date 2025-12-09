# Feature Idea: Quiz-to-Form Integration

## Overview
Connect the "Adulting Quiz" (which identifies user needs) directly to the "Smart Form Filler". When the quiz identifies that a user needs a specific government form (e.g., "You need to apply for a Passport"), they should be able to click a button to immediately start that process with the form pre-loaded or ready for upload.

## User Story
1.  **User takes the Quiz:** "Do you have a valid passport?" -> "No".
2.  **Quiz Result:** "Recommended Action: Apply for a Canadian Adult Passport."
3.  **Action:** User clicks a "Start Application" button next to the recommendation.
4.  **Transition:** The user is redirected to the `/document-analyzer` page (Smart Form Filler).
5.  **State Transfer:**
    *   Ideally, the "Passport Application Form (PDF)" is automatically fetched and loaded into the analyzer.
    *   OR, the user is prompted to upload the specific PDF linked from the result.
6.  **Auto-fill:** The Analyzer uses the user's existing profile data (if logged in) to pre-fill the known fields (Name, DOB, Address) before they even upload a scanned ID.

## Technical Requirements

### 1. Form Registry (Backend)
We need a way to store "Standard Forms" that the system knows about.
*   **New Model:** `StandardForm`
    *   `title`: "Adult General Passport Application"
    *   `code`: "PPTC 153"
    *   `file`: The blank PDF file itself (stored in media or static).
    *   `description`: "For Canadians 16 years of age or over..."

### 2. Quiz Logic Update (Frontend/Backend)
*   The quiz results need to return not just text, but a `form_id` or `action_url` linking to the specific `StandardForm`.

### 3. Frontend Integration
*   **Quiz Component:** Render a "Fill Now" button if a result has an associated form.
*   **DocumentAnalyzer Component:**
    *   Accept a prop or URL parameter (e.g., `?load_form=PPTC153`).
    *   If present, fetch the blank PDF from the backend instead of waiting for a user upload.
    *   Display the "Analyze" step as "Pre-filling from Profile..." instead of "Analyzing Document..." (since it's a blank form, we are filling *it*, not reading *from* it initially, although we might want to read *from* a user's uploaded ID to fill the blank form).

## Workflow Variations

*   **Variation A (Blank Form + Profile Data):**
    *   Input: Blank PDF from Registry + User Profile Data from DB.
    *   Process: AI maps Profile Data -> PDF Fields.
    *   Output: Filled PDF.

*   **Variation B (Scanned ID + Blank Form):**
    *   Input: User uploads Photo ID (Driver's License) + Blank PDF from Registry.
    *   Process: AI extracts ID info -> Maps to PDF Fields.
    *   Output: Filled PDF.

## Next Steps
1.  Define the `StandardForm` model in `backend/forms/models.py`.
2.  Create a "seed" command to populate it with a few common forms (Passport, SIN, Tax Return).
3.  Update the `DocumentAnalyzer` to support a "Load Template" mode.
