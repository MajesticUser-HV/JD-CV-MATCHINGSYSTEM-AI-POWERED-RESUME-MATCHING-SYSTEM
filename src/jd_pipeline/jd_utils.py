import pdfplumber
import docx
import os
from typing import Optional


def extract_text_from_pdf(file_path: str) -> str:
    """
    Extracts text from a PDF file using pdfplumber.
    Returns clean text or raises FileNotFoundError.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"PDF not found: {file_path}")

    text = ""

    try:
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                content = page.extract_text()
                if content:
                    text += content + "\n"

    except Exception as e:
        raise RuntimeError(f"Error reading PDF: {e}")

    return clean_text(text)


def extract_text_from_docx(file_path: str) -> str:
    """
    Extracts text from a DOCX file using python-docx.
    """
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"DOCX not found: {file_path}")

    try:
        doc = docx.Document(file_path)
        text = "\n".join([para.text for para in doc.paragraphs])
    except Exception as e:
        raise RuntimeError(f"Error reading DOCX: {e}")

    return clean_text(text)


def extract_text(file_path: str) -> str:
    """
    Automatically detects file type (PDF/DOCX/TXT)
    and extracts text accordingly.
    """

    extension = file_path.lower().split(".")[-1]

    if extension == "pdf":
        return extract_text_from_pdf(file_path)

    elif extension == "docx":
        return extract_text_from_docx(file_path)

    elif extension == "txt":
        with open(file_path, "r", encoding="utf-8") as f:
            return clean_text(f.read())

    else:
        raise ValueError(f"Unsupported file type: .{extension}")


def clean_text(text: Optional[str]) -> str:
    """
    Cleans raw extracted text:
    - Removes tabs, extra spaces
    - Normalizes line breaks
    """

    if not text:
        return ""

    # Replace unnecessary whitespace
    text = text.replace("\t", " ").replace("\r", " ")

    # Remove multiple spaces
    text = " ".join(text.split())

    return text.strip()


def split_into_sentences(text: str) -> list:
    """
    Splits JD text into sentence-like chunks.
    Useful for skill extraction, experience extraction in parser.
    """

    if not text:
        return []

    # Simple sentence splitting
    sentences = text.replace("\n", " ").split(".")
    sentences = [s.strip() for s in sentences if s.strip()]

    return sentences


def read_sample_jd(jd_name: str) -> str:
    """
    Helper to load JD from your data/sample_jds folder.
    Example: read_sample_jd("python_dev.pdf")
    """

    base_path = "data/sample_jds"
    file_path = os.path.join(base_path, jd_name)

    return extract_text(file_path)
