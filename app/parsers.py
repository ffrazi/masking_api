import io
import pdfplumber
import pandas as pd
from PIL import Image
import pytesseract
import openpyxl
from .masking import mask_text_preserve_headings
from .masking import extract_pdf_text
from .masking import mask_value


def mask_excel(file_bytes: bytes) -> bytes:
    wb = openpyxl.load_workbook(io.BytesIO(file_bytes))
    for sheet in wb.worksheets:
        for row in sheet.iter_rows():
            for cell in row:
                if isinstance(cell.value, str):
                    cell.value = mask_value(cell.value)
    out = io.BytesIO()
    wb.save(out)
    out.seek(0)
    return out.read()


def mask_pdf(content: bytes) -> bytes:
    text = extract_pdf_text(content)           # however you’re extracting text
    masked_text = mask_text_preserve_headings(text)
    return masked_text.encode("utf-8")

def mask_image(file_bytes: bytes) -> bytes:
    image = Image.open(io.BytesIO(file_bytes))
    text = pytesseract.image_to_string(image)
    masked = mask_text_preserve_headings(text)
    return masked.encode()

