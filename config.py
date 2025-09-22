# config.py
import os
from dotenv import load_dotenv
load_dotenv()

# Load Gemini API key
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

# Model for text understanding
DOC_MODEL = "models/gemini-2.5-flash"
LANGUAGE_MODEL = "models/gemini-2.5-flash"

# Input and output directories
INPUT_DIR = "INPUT"
OUTPUT_DIR = "OUTPUT"

# Log file path
LOG_FILE = "pipeline.log"

# Verbosity flag
VERBOSE = True