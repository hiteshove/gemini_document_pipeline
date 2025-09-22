import os
from doc_processor import process_document
from utils import log_message
from config import INPUT_DIR
import concurrent.futures

def process_file(file):
    pdf_path = os.path.join(INPUT_DIR, file)
    try:
        process_document(pdf_path)
    except Exception as e:
        log_message(f"❌ Failed to process {pdf_path}: {str(e)}")

def main():
    print(f"There are {len(os.listdir(INPUT_DIR))} files in the input directory.")
    files = os.listdir(INPUT_DIR)
    files = [f.lower() for f in files if f.lower().endswith(".pdf")]
    print(f"Processing {len(files)} PDF files...")

    with concurrent.futures.ThreadPoolExecutor() as executor:
        executor.map(process_file, files)

if __name__ == "__main__":
    main()
