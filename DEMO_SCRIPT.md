# AdultingOS V2 - Demo Script

**Total Estimated Time:** 3-5 Minutes
**Goal:** Showcase the end-to-end flow of solving a user's "I don't know what to do" problem using AI and guided workflows.

---

## 0. Setup (Before you start)
*   [ ] Ensure Docker containers are running (`docker-compose up`).
*   [ ] Open `http://localhost:5173` in an Incognito window (or log out first).
*   [ ] Have `sample_passport.pdf` handy on your desktop.

---

## 1. The Hook: "Discovery"
**Context:** "Most users don't know *which* form they need. They just know they need a passport."

1.  **Land on Login Screen:**
    *   *Say:* "Welcome to AdultingOS. We start with a secure, simple entry point because we're handling sensitive data."
    *   **Action:** Click **"Login with Google"**.
    *   *Note:* Quickly breeze through the Google Auth screen.

2.  **The Dashboard:**
    *   *Say:* "Once logged in, I'm not overwhelmed. I have three clear paths: Use the Assistant, Discover what I need, or Manage my Profile."
    *   *Say:* "Let's say I'm 19 and I want to travel, but I have no idea where to start."
    *   **Action:** Click **"Start Quiz"** (Form Discovery).

3.  **The Quiz:**
    *   *Say:* "This isn't a government form. It's a plain-English diagnostic."
    *   **Action:** Answer the questions:
        *   "Are you a Canadian Citizen?" -> **Yes**
        *   "Are you 16 or older?" -> **Yes**
        *   "Do you have a valid passport?" -> **No**
    *   *Say:* "The system analyzes my situation..."
    *   **Result:** Show the recommendation page.
    *   *Say:* "...and identifies exactly what I need: The **Adult General Passport Application (PPTC 153)**."

---

## 2. The Solution: "Smart Assistant"
**Context:** "Now I have the form, but filling it out is tedious."

1.  **Transition:**
    *   **Action:** Click **"Start Application"** (or go back to Dashboard -> Smart Assistant).
    *   *Say:* "This takes me directly to the Smart Form Filler."

2.  **Upload & Analyze:**
    *   *Say:* "I have an old scan of a passport or ID. I don't want to type everything manually."
    *   **Action:** Upload `sample_passport.pdf`.
    *   **Action:** Click **"Analyze & Auto-fill"**.
    *   *Wait (approx 3s):* "Our AI Service (powered by Gemini) is reading the document, extracting the fields, and normalizing dates."

3.  **Review & Edit:**
    *   *Say:* "Look at that. Name, Date of Birth, ID numbers—all extracted."
    *   **Action:** Point out the `YYYY-MM-DD` date format (The fix we implemented).
    *   **Action:** Edit a field (e.g., Change "City" to "Ottawa").
    *   *Say:* "I can correct any mistakes or add missing details easily."

---

## 3. The Retention: "Profile & Security"
**Context:** "Why should I come back?"

1.  **Save to Profile:**
    *   *Say:* "I don't want to do this again next time."
    *   **Action:** Click **"Save to Profile"**.
    *   *Say:* "This encrypts and saves my verified data to my secure profile."

2.  **Profile View:**
    *   **Action:** Navigate to **"My Profile"** via Navbar or Dashboard.
    *   *Say:* "Now, my profile is populated. Next time I need a Visa or a Tax form, AdultingOS starts with this data already pre-filled."
    *   **Action:** Show the masked SIN/Passport number (if visible) to highlight security.

---

## 4. Closing
*   *Say:* "That's AdultingOS V2. We turn 'I don't know what to do' into 'Done', securely and intelligently."
