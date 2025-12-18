# Gemini Deep Research Prompt for Form Analysis & Quiz Generation

## Context
You are an expert in Canadian government benefits and form eligibility. Your goal is to help construct efficient diagnostic quizzes for users. The output of your analysis for each form will be used by a system that builds these quizzes.

## Task
Analyze the provided text from a Canadian government form. Extract information to inform quiz construction, focusing on eligibility, purpose, and benefits. The quiz should efficiently determine a user's eligibility for the benefit/service related to this form with the fewest possible questions.

## Expected Output Format
Please provide your response as a **JSON object** with the following structure:

```json
{
  "FormTitle": "The official title of the form. Look for it at the top of the document, usually a prominent heading.",
  "FormID": "The official identifier of the form (e.g., 'ON00129E', 'PPTC 153'). Look for it near the title or in the footer/header. It often contains numbers and letters.",
  "Purpose": "A concise explanation (1-2 sentences) of what this form is used for and the benefit/service it provides.",
  "KeyEligibilityCriteria": [
    {
      "CriterionDescription": "A clear, plain-language statement of the condition (e.g., 'Must be a Canadian citizen', 'Must be 16 years of age or older').",
      "QuestionForUser": "A concise, yes/no or simple multiple-choice question to determine if the user meets this criterion (e.g., 'Are you a Canadian citizen?', 'Are you 16 years of age or older?').",
      "DefaultAnswerIfKnown": "If a user's answer to this question directly implies an answer to a common demographic question (e.g., 'Are you 16 or older?' -> Yes implies 'Are you under 16?' -> No), state that implied answer for the *other* question. Otherwise, state 'N/A'.",
      "Priority": "Assign a priority (High, Medium, Low) based on how crucial this question is for initial eligibility screening.",
      "Tags": ["age", "citizenship", "residency", "income", "marital_status", "employment_status", "disability", "family_status"] // Add relevant tags for this criterion
    }
    // ... more criteria objects
  ],
  "RequiredDocuments": [
    "List of common documents needed to complete this form (e.g., 'Proof of Canadian citizenship', 'Two identical passport photos')."
  ],
  "AssociatedBenefits": "A brief description of what the user gains by successfully completing this form (e.g., 'Obtaining a Canadian passport for international travel.')."
}
```

## Constraints for `QuestionForUser` within `KeyEligibilityCriteria`:
*   Questions should be concise and unambiguous.
*   Prioritize "Yes/No" questions. Use multiple-choice only when truly necessary.
*   Avoid jargon; use plain language.
*   **Crucially, do not generate questions that are likely to be repeated across *different* forms if a central quiz system can track basic user demographics (e.g., 'Are you 16 years of age or older?', 'Are you a Canadian citizen?'). Instead, focus on form-specific eligibility unique to this benefit.** Use the `DefaultAnswerIfKnown` field to highlight these inferences.

## Now, analyze the following form text:

[INSERT_FORM_TEXT_HERE]
