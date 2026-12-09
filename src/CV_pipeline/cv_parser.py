import pdfplumber
import json
from src.api.main_api import model


def extract_pdf_text(pdf_path: str) -> str:
    """Extract raw text from the CV PDF."""
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            t = page.extract_text()
            if t:
                text += t + "\n"
    return text.strip()


def parse_cv(pdf_path: str) -> dict:
    """Parse CV using Gemini → return structured JSON."""
    raw_text = extract_pdf_text(pdf_path)

    prompt = f"""
Parse this resume into STRICT JSON format.

Only respond with JSON. No explanation.

JSON structure:
{{
  "name": "",
  "email": "",
  "phone": "",
  "skills": [],
  "education": [],
  "experiences": [
    {{
      "company": "",
      "title": "",
      "start_date": "",
      "end_date": "",
      "description": ""
    }}
  ],
  "projects": []
}}

Resume:
\"\"\"{raw_text}\"\"\"
"""

    response = model.generate_content(prompt)
    text = response.text

    # Try parse JSON directly
    try:
        return json.loads(text)
    except:
        # Fallback – extract JSON portion
        start = text.find("{")
        end = text.rfind("}") + 1
        try:
            return json.loads(text[start:end])
        except:
            return {"error": "Failed to parse JSON", "raw_response": text}
