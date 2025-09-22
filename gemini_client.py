import google.generativeai as genai
import os
from dotenv import load_dotenv
from config import DOC_MODEL

# Load environment variables from .env
load_dotenv()

# Configure Gemini
API_KEY = os.getenv("GEMINI_API_KEY")
#DOC_MODEL = os.getenv("LANGUAGE_MODEL")

if not API_KEY:
    raise RuntimeError("❌ GEMINI_API_KEY not found. Please set it in your .env file.")

genai.configure(api_key=API_KEY)

def analyze_document_with_gemini(text: str, doc_name: str) -> str:
    """
    Sends text to Gemini for analysis.
    """
    model = genai.GenerativeModel(DOC_MODEL)
    try:
        response = model.generate_content(text)
        return response.text
    except Exception as e:
        raise RuntimeError(f"Gemini API error for {doc_name} using {DOC_MODEL}: {str(e)}")
