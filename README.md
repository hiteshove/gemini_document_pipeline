Gemini Document Pipeline

A Python pipeline for processing PDF documents with hybrid text extraction (PyMuPDF + OCR) and semantic enrichment using Google’s Gemini models. The pipeline extracts text, splits it into chunks, sends each chunk to Gemini for structured analysis, and saves the enriched results as JSON.

🚀 Features

PDF text extraction with fallback to OCR (pytesseract with eng+ita).

Smart chunking (~4000 chars per chunk) to fit model input limits.

Gemini integration (google-generativeai) with strict JSON-only prompting.

Resilient retries with exponential backoff.

Safe JSON parsing to handle malformed model responses.

Structured output: JSON results saved in output_json/.

Logging: Pipeline activity recorded in pipeline.log.
