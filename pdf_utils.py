import io
import fitz
import pdfplumber
import pytesseract
from PIL import Image

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"


def extract_text_by_page(pdf_bytes):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    return [{"page": i + 1, "text": p.get_text()} for i, p in enumerate(doc)]


def extract_tables(pdf_file):
    text = ""
    with pdfplumber.open(pdf_file) as pdf:
        for i, page in enumerate(pdf.pages, start=1):
            for table in page.extract_tables():
                text += f"\n[Table from page {i}]\n"
                for row in table:
                    text += " | ".join(cell or "" for cell in row) + "\n"
    return text


def extract_ocr(pdf_bytes):
    doc = fitz.open(stream=pdf_bytes, filetype="pdf")
    ocr_pages = []

    for i, page in enumerate(doc, start=1):
        page_text = ""
        for img in page.get_images(full=True):
            base = doc.extract_image(img[0])
            image = Image.open(io.BytesIO(base["image"]))
            page_text += pytesseract.image_to_string(image)

        if page_text.strip():
            ocr_pages.append({"page": i, "text": page_text})

    return ocr_pages
