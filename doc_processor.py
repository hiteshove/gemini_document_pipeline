import os
import json
import fitz  # PyMuPDF
import pytesseract
from PIL import Image
import io
import re
import time
import random

from config import DOC_MODEL, VERBOSE
from gemini_client import analyze_document_with_gemini
from utils import save_json, log_message

# -------------------------
# PDF TEXT EXTRACTION
# -------------------------
def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extracts text from PDF. If no text layer, uses OCR.
    """
    doc = fitz.open(pdf_path)
    full_text = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        text = page.get_text()

        if not text.strip():  # if empty, fallback to OCR
            pix = page.get_pixmap(dpi=300)
            img = Image.open(io.BytesIO(pix.tobytes("png")))
            text = pytesseract.image_to_string(img, lang="eng+ita")
        full_text.append(text)

    return "\n".join(full_text)


# -------------------------
# CLEAN GEMINI RESPONSE
# -------------------------
def clean_gemini_response(raw_response: str) -> str:
    """
    Removes Markdown fences if Gemini outputs them.
    """
    cleaned = re.sub(r"^```[a-zA-Z]*\n?", "", raw_response.strip())
    cleaned = re.sub(r"```$", "", cleaned.strip())
    return cleaned


# -------------------------
# SAFE JSON PARSER
# -------------------------
def safe_json_parse(raw_response: str):
    """
    Try to parse Gemini response into JSON.
    Attempts cleanup if response isn't valid JSON.
    """
    try:
        return json.loads(raw_response)
    except:
        # Try extracting JSON between first { and last }
        start = raw_response.find("{")
        end = raw_response.rfind("}")
        if start != -1 and end != -1 and end > start:
            try:
                return json.loads(raw_response[start:end+1])
            except:
                return None
    return None


# -------------------------
# RETRY WRAPPER
# -------------------------
def call_with_retry(func, *args, retries=3, **kwargs):
    """
    Retry logic with exponential backoff.
    """
    for attempt in range(retries):
        try:
            return func(*args, **kwargs)
        except Exception as e:
            wait = (2 ** attempt) + random.random()
            log_message(f"⚠️ Retry {attempt+1}/{retries} after error: {e}. Waiting {wait:.2f}s")
            time.sleep(wait)
    raise

# -------------------------
# PDF TEXT EXTRACTION
# -------------------------
def preprocess(text: str) -> str:
    """
    Basic text preprocessing: normalize whitespace, remove non-printable chars.
    """
    text = re.sub(r'\s+', ' ', text)  # collapse whitespace
    text = ''.join(c for c in text if c.isprintable())  # remove non-printable
    return text.strip()


# -------------------------
# MAIN PROCESSING
# -------------------------
def process_document(pdf_path: str):
    """
    Full pipeline for one PDF:
    - Extract text
    - Chunk text
    - Send to Gemini (with retries)
    - Locally merge results into a single JSON
    - Save JSON
    """
    log_message(f"Processing {pdf_path}...")

    extracted_text = extract_text_from_pdf(pdf_path)

    # ---- SMART CHUNKING (split by paragraphs) ----
    MAX_CHARS = 400
    paragraphs = re.split(r'\n\s*\n', extracted_text)
    chunks, current = [], ""

    for para in paragraphs:
        if len(current) + len(para) < MAX_CHARS:
            current += para + "\n\n"
        else:
            chunks.append(current.strip())
            current = para + "\n\n"
    if current.strip():
        chunks.append(current.strip())

    all_responses = []

    # ---- PROCESS EACH CHUNK ----
    if VERBOSE:
        print(f"🧩 Document {pdf_path} split into {len(chunks)} chunks.")
    for idx, chunk in enumerate(chunks):
        try:
            chunk = preprocess(chunk)

            # Strict JSON-only prompt
            prompt = (
                "Return ONLY valid JSON. "
                "Your response MUST start with '{' and end with '}'. "
                "Do not include markdown, explanations, or comments. "
                "If no structured data is found, return {}. "
                f"Chunk {idx+1} of document:\n\n{chunk}"
            )

            print(f"➡️ Sending chunk {idx+1}/{len(chunks)} to Gemini...")
            raw_response = call_with_retry(
                analyze_document_with_gemini,
                prompt,
                f"{os.path.basename(pdf_path)}_part{idx+1}"
            )
            cleaned_response = clean_gemini_response(raw_response)

            parsed_json = safe_json_parse(cleaned_response)
            if parsed_json is not None:
                all_responses.append(parsed_json)
            else:
                all_responses.append({
                    "error": f"Failed to parse chunk {idx+1}",
                    "raw": raw_response
                })
                log_message(f"❌ JSON parsing failed for {pdf_path}, chunk {idx+1}")

        except Exception as e:
            all_responses.append({
                "error": f"Gemini API failed on chunk {idx+1}: {str(e)}"
            })
            log_message(f"❌ Gemini request failed for {pdf_path}, chunk {idx+1}")

    # ---- LOCAL MERGE STEP ----
    enriched_data = {
        "document": os.path.basename(pdf_path),
        "model_used": DOC_MODEL,
        "chunks": all_responses
    }

    # ---- SAVE OUTPUT ----
    filename = os.path.basename(pdf_path).replace(".pdf", ".json")
    save_json(enriched_data, filename)
    log_message(f"✅ Completed {pdf_path}")
