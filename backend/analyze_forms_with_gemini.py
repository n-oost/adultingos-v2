import os
import json
import time
import random
import logging
import sys
from pypdf import PdfReader, errors
import google.generativeai as genai
from google.api_core import exceptions
from dotenv import load_dotenv

# --- Configuration ---
FORMS_DIR = "../forms/ontario"
GEMINI_PROMPT_PATH = "../docs/GEMINI_QUIZ_PROMPT.md"
OUTPUT_JSON_DIR = "quizzes/gemini_analyses"
LOG_FILE = "gemini_processing.log"
GEMINI_MODEL_NAME = 'models/gemini-2.5-flash'
REQUEST_DELAY = 10 # seconds between API calls to avoid rate limits
MAX_RETRIES_PER_MODEL = 3 # For Gemini API calls
BASE_BACKOFF_SECONDS = 4 # Base wait time for exponential backoff

MODEL_FALLBACK_CHAIN = [
    'models/gemini-2.5-flash',
    'models/gemini-2.0-flash',
    'models/gemini-1.5-flash'
]

# --- Setup Logging ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler(sys.stdout)
    ]
)
logger = logging.getLogger("FormAnalyzer")

def configure_gemini():
    load_dotenv()
    api_key = os.getenv("GOOGLE_API_KEY")
    # Fallback check (safety net)
    if not api_key:
        # Check if user set it in the shell environment passed to python
        api_key = os.environ.get("GOOGLE_API_KEY")
        
    if not api_key:
        logger.critical("GOOGLE_API_KEY not found in env.")
        raise ValueError("GOOGLE_API_KEY not found. Please set it in backend/.env")
        
    if "AIzaSy" not in api_key:
        logger.critical("Invalid API Key format.")
        raise ValueError("Invalid Google API Key format.")
        
    genai.configure(api_key=api_key)
    logger.info("Gemini API configured successfully.")

def extract_text_from_pdf(pdf_path, max_chars=4000):
    """Extracts and truncates text from PDF."""
    text = ""
    try:
        reader = PdfReader(pdf_path)
        for page in reader.pages:
            extracted = page.extract_text()
            if extracted:
                text += extracted + "\n"
        
        truncated_text = text.strip()
        if len(truncated_text) > max_chars:
            logger.debug(f"Truncating {pdf_path} from {len(truncated_text)} to {max_chars} chars.")
            truncated_text = truncated_text[:max_chars] + "\n...[TRUNCATED]..."
        
        return truncated_text
    except errors.PdfReadError:
        logger.warning(f"Corrupt/Encrypted PDF: {pdf_path}")
        return None
    except Exception as e:
        logger.error(f"Text extraction failed for {pdf_path}: {e}")
        return None

def load_prompt_template(prompt_path):
    try:
        with open(prompt_path, 'r') as f:
            return f.read()
    except FileNotFoundError:
        logger.critical(f"Prompt template not found at {prompt_path}")
        sys.exit(1)

def analyze_with_fallback(prompt_text, file_id):
    """Tries the model chain with retries."""
    
    last_error = None

    for model_name in MODEL_FALLBACK_CHAIN:
        logger.info(f"[{file_id}] Attempting with model: {model_name}")
        model = genai.GenerativeModel(model_name)
        
        for attempt in range(MAX_RETRIES_PER_MODEL):
            try:
                # Add jitter to avoid thundering herd
                time.sleep(random.uniform(0.5, 1.5))
                
                response = model.generate_content(prompt_text)
                
                if not response.text:
                    raise ValueError("Empty response from API (blocked?)")

                # Sanitize JSON
                raw_json = response.text.strip()
                if raw_json.startswith("```json"):
                    raw_json = raw_json[7:]
                if raw_json.startswith("```"):
                    raw_json = raw_json[3:]
                if raw_json.endswith("```"):
                    raw_json = raw_json[:-3]
                raw_json = raw_json.strip()

                return json.loads(raw_json)

            except json.JSONDecodeError:
                logger.warning(f"[{file_id}] Invalid JSON from {model_name} (Attempt {attempt+1}).")
                continue # Retry same model
                
            except exceptions.ResourceExhausted:
                # 429 - Rate Limited
                sleep_time = (BASE_BACKOFF_SECONDS * (2 ** attempt)) + random.uniform(0, 1)
                logger.warning(f"[{file_id}] Rate Limit ({model_name}). Sleeping {sleep_time:.2f}s before retry {attempt+1}/{MAX_RETRIES_PER_MODEL}...")
                time.sleep(sleep_time)
                continue # Retry same model
            
            except exceptions.PermissionDenied:
                # 403 - API Key issues
                logger.critical(f"[{file_id}] API Key Rejected ({model_name}, Attempt {attempt+1}). Fatal error. Stopping analysis.")
                sys.exit(1) # Fatal error for this file, and likely all subsequent ones.

            except Exception as e:
                # Catch-all for other API errors
                last_error = e
                logger.error(f"[{file_id}] Error with {model_name} (Attempt {attempt+1}/{MAX_RETRIES_PER_MODEL}): {e}")
                # Break retry loop for this model, try next in chain
                break 
    
    # If loop finishes without success
    logger.error(f"[{file_id}] FAILED ALL MODELS. Last error: {last_error}")
    return None

def main():
    if not os.path.exists(FORMS_DIR):
        logger.critical(f"Forms dir {FORMS_DIR} missing.")
        return
    if not os.path.exists(OUTPUT_JSON_DIR):
        os.makedirs(OUTPUT_JSON_DIR)

    configure_gemini()
    prompt_template = load_prompt_template(GEMINI_PROMPT_PATH)

    pdf_files = [f for f in os.listdir(FORMS_DIR) if f.lower().endswith('.pdf')]
    total_files = len(pdf_files)
    logger.info(f"Starting batch analysis for {total_files} forms.")

    skipped = 0
    processed = 0
    failed = 0

    for i, pdf_filename in enumerate(pdf_files):
        form_id = os.path.splitext(pdf_filename)[0]
        output_path = os.path.join(OUTPUT_JSON_DIR, f"{form_id}.json")

        # 1. Idempotency Check
        if os.path.exists(output_path) and os.path.getsize(output_path) > 0:
            # logger.debug(f"Skipping {form_id} (Completed)")
            skipped += 1
            continue

        # Progress log every 10 files
        if processed % 10 == 0:
            logger.info(f"Progress: {i}/{total_files} | Processed: {processed} | Skipped: {skipped} | Failed: {failed}")

        # 2. Extract Text
        pdf_path = os.path.join(FORMS_DIR, pdf_filename)
        form_text = extract_text_from_pdf(pdf_path)

        if not form_text or len(form_text) < 50:
            logger.warning(f"[{form_id}] Text too short/empty. Skipping.")
            failed += 1
            continue

        # 3. Analyze
        final_prompt = prompt_template.replace("[INSERT_FORM_TEXT_HERE]", form_text)
        
        result_json = analyze_with_fallback(final_prompt, form_id)

        if result_json:
            # Inject explicit ID just in case
            if 'FormID' not in result_json or not result_json['FormID']:
                result_json['FormID'] = form_id
                
            with open(output_path, 'w') as f:
                json.dump(result_json, f, indent=2)
            processed += 1
            logger.info(f"[{form_id}] Success.")
        else:
            failed += 1

    logger.info("Batch Processing Complete.")
    logger.info(f"Total: {total_files} | Processed: {processed} | Skipped: {skipped} | Failed: {failed}")

if __name__ == "__main__":
    main()