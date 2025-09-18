# config.py
import os

# Load Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "YOUR_API_KEY_HERE")

# Model for text understanding
DOC_MODEL = "gemini-2.5-flash"

# Directories
INPUT_DIR = "input_docs"
OUTPUT_DIR = "output_docs"
