import pdfplumber
import re


def extract_text_from_pdf(pdf_path: str) -> str:
    text_parts = []
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text_parts.append(t)
    except Exception as e:
        raise Exception(f"PDF parse error: {str(e)}")

    if not text_parts:
        return ""

    full = "\n".join(text_parts)
    full = re.sub(r"[ \t]+", " ", full)
    full = re.sub(r"\n{3,}", "\n\n", full)
    return full.strip()
