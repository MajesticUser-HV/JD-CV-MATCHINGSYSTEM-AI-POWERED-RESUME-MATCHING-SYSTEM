# import pdfplumber
# import json
# from src.api.main_api import model
# from src.CV_pipeline.experience_utils import calculate_experience_years

# def extract_pdf_text(pdf_path: str) -> str:
#     """Extract raw text from the CV PDF."""
#     text = ""
#     try:
#         with pdfplumber.open(pdf_path) as pdf:
#             for page in pdf.pages:
#                 t = page.extract_text()
#                 if t:
#                     text += t + "\n"
#         return text.strip()

#     except Exception as e:
#         print(f"[WARN] Failed to read PDF {pdf_path}: {e}")
#         return ""

# def parse_cv(pdf_path: str) -> dict:
#     """Parse CV using Gemini → return structured JSON."""
#     raw_text = extract_pdf_text(pdf_path)
#     if not raw_text:
#         return {
#             "error": "Invalid or unreadable PDF",
#             "name": "",
#             "skills": [],
#             "education": [],
#             "experiences": [],
#             "projects": []
#         }

#     prompt = f"""
# Parse this resume into STRICT JSON format.

# Only respond with valid JSON. No explanation.

# You MUST calculate total professional experience accurately.

# Rules for experience calculation:
# 1. If the profile summary explicitly mentions total experience
#    (e.g. "4+ years", "3 years experience"), extract and use that value.
# 2. Otherwise, calculate experience from work history dates.
# 3. Support formats like:
#    - 2019 – 2022
#    - Jan 2019 – Mar 2022
#    - Aug 2021 – Present
# 4. Treat "Present" or "Current" as today's date.
# 5. Calculate total experience in YEARS WITH DECIMALS (e.g. 3.5).
# 6. If months are available, include them accurately.

# JSON structure:
# {{
#   "name": "",
#   "email": "",
#   "phone": "",
#   "profile_summary": "",
#   "skills": [],
#   "education": [],
#   "experiences": [
#     {{
#       "company": "",
#       "title": "",
#       "start_date": "",
#       "end_date": "",
#       "description": ""
#     }}
#   ],
#   "projects": [],
#   "experience_years": 0
# }}

# Resume:
# \"\"\"{raw_text}\"\"\"
# """

#     response = model.generate_content(prompt)
#     text = response.text

#     # Try parse JSON directly
#     try:
#         data = json.loads(text)
#     except:
#         # Fallback – extract JSON portion
#         start = text.find("{")
#         end = text.rfind("}") + 1
#         try:
#             data = json.loads(text[start:end])
#         except:
#             return {"error": "Failed to parse JSON", "raw_response": text}


#     if not data.get("experience_years") or data.get("experience_years", 0) == 0:
#         data["experience_years"] = calculate_experience_years(
#             data.get("experiences", [])
#         )

#     return data


import pdfplumber
import json
import re
from datetime import datetime
from src.api.main_api import model
from src.CV_pipeline.experience_utils import calculate_experience_years


def extract_pdf_text(pdf_path: str) -> str:
    text = ""
    try:
        with pdfplumber.open(pdf_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n"
        return text.strip()
    except Exception as e:
        print(f"[WARN] Failed to read PDF {pdf_path}: {e}")
        return ""


def _extract_years_from_summary(summary: str) -> float:
    """
    Extract experience from profile summary like:
    - "4+ years"
    - "3 years experience"
    - "around 5.5 years"
    """
    if not summary:
        return 0

    match = re.search(r"(\d+(\.\d+)?)\s*\+?\s*years?", summary.lower())
    if match:
        return float(match.group(1))

    return 0


def parse_cv(pdf_path: str) -> dict:
    raw_text = extract_pdf_text(pdf_path)
    if not raw_text:
        return {
            "error": "Invalid or unreadable PDF",
            "name": "",
            "skills": [],
            "education": [],
            "experiences": [],
            "projects": []
        }

    prompt = f"""
Parse this resume into STRICT JSON format.

Only return valid JSON. No explanation.

Rules:
- Extract work experience dates EXACTLY as written.
- Do NOT calculate experience years.
- Dates may be like:
  "2019 - 2022"
  "Jan 2020 - Mar 2023"
  "Aug 2021 - Present"

JSON structure:
{{
  "name": "",
  "email": "",
  "phone": "",
  "profile_summary": "",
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

    try:
        data = json.loads(text)
    except:
        start = text.find("{")
        end = text.rfind("}") + 1
        try:
            data = json.loads(text[start:end])
        except:
            return {"error": "Failed to parse JSON", "raw_response": text}


    summary_years = _extract_years_from_summary(
        data.get("profile_summary", "")
    )

    calculated_years = calculate_experience_years(
        data.get("experiences", [])
    )

    data["experience_years"] = max(summary_years, calculated_years)

    return data
