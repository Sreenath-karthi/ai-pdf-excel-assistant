# AI PDF Assistant (Gemini)

## Features
- PDF text, OCR, table extraction
- Large PDF chunking
- Page-number citations
- Streaming AI responses
- Conversation memory
- Clean Streamlit UI

## Tech Stack
- Python 3.10
- Streamlit
- Gemini 2.5 Flash
- PyMuPDF, Tesseract OCR

## How it works
1. PDF is parsed page-by-page
2. Content is chunked to avoid token limits
3. Gemini answers per chunk
4. Answers are streamed and cited
5. Conversation memory enables follow-ups

## Interview Explanation
This project demonstrates real-world LLM engineering:
- Token management
- Hallucination control
- UX optimization
- Modular architecture
