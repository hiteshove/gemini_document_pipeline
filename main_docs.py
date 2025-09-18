import os
from doc_processor import process_document
from utils import log_message

INPUT_DIR = "input_docs"

def main():
    for file in os.listdir(INPUT_DIR):
        if file.lower().endswith(".pdf"):
            pdf_path = os.path.join(INPUT_DIR, file)
            try:
                process_document(pdf_path)
            except Exception as e:
                log_message(f"❌ Failed to process {pdf_path}: {str(e)}")

if __name__ == "__main__":
    main()
