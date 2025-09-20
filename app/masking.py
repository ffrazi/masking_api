# app/masking.py
import re
import io
# --- core masking of just the VALUE part ---
def mask_value(value: str) -> str:
    if not value:
        return ""
    text = str(value)

    # Names: Capitalized first + last + optional middle
    text = re.sub(r'\b[A-Z][a-z]+(?:\s[A-Z][a-z]+){0,2}\b', 'John Doe', text)

    # Names: all caps words
    text = re.sub(r'\b[A-Z]{2,}\b', 'John Doe', text)

    # Dates: MM/DD/YYYY, DD/MM/YYYY, Month DD, YYYY
    text = re.sub(r'\b\d{2}[-/]\d{2}[-/]\d{4}\b', 'DD/MM/YYYY', text)
    text = re.sub(r'\b\d{1,2}\s?[A-Za-z]+\s?\d{4}\b', 'DD/MM/YYYY', text)

    # Aadhaar/SSN: US SSN 123-45-6789 or similar
    text = re.sub(r'\b\d{3}-\d{2}-\d{4}\b', 'XXX-XX-XXXX', text)

    # Indian Aadhaar
    text = re.sub(r'\b\d{4}\s?\d{4}\s?\d{4}\b', 'XXXX XXXX XXXX', text)

    # Phone numbers: US or Indian
    text = re.sub(r'\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}', '(000)000-0000', text)
    text = re.sub(r'\b(\+91[-\s]?)?\d{10}\b', 'XXXXXXXXXX', text)

    # Emails
    text = re.sub(r'\b[\w\.-]+@[\w\.-]+\b', 'dummy@example.com', text)

    # Addresses: street keywords
    address_keywords = ['STREET', 'ROAD', 'LANE', 'BLVD', 'AVENUE', 'DRIVE', 'APT', 'SUITE', 'FL', 'MIAMI']
    for kw in address_keywords:
        text = re.sub(rf'\b{kw}\b', 'REDACTED', text, flags=re.IGNORECASE)

    # NPI / Member IDs / Group Numbers
    text = re.sub(r'\b\d{8,10}\b', 'XXXXXXXXXX', text)

    # PIN codes / ZIP codes
    text = re.sub(r'\b\d{5,6}\b', 'XXXXX', text)

    return text.strip()

# --- high-level masking of entire text while preserving headings ---
def mask_text_preserve_headings(text: str) -> str:
    """
    Goes through each line, masks only values after ':'.
    """
    if not text:
        return ""

    masked_lines = []
    for line in text.splitlines():
        if ':' in line:
            key, value = line.split(':', 1)  # split only once
            masked_value = mask_value(value)
            masked_lines.append(f"{key}:{masked_value}")
        else:
            # no colon – mask whole line if needed
            masked_lines.append(mask_value(line))
    return "\n".join(masked_lines)
import pdfplumber

def extract_pdf_text(content: bytes) -> str:
    text = ""
    with pdfplumber.open(io.BytesIO(content)) as pdf:
        for page in pdf.pages:
            text += page.extract_text() + "\n"
    return text
