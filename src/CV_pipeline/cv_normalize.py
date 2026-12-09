# import json
# from src.api.main_api import model
# from datetime import datetime
# import re

# def _parse_date(text: str):
#     """
#     Parse dates like:
#     - Jan 2020
#     - 2020
#     - Mar 2021
#     - Present / Current
#     """
#     if not text:
#         return None

#     text = text.lower().strip()

#     if "present" in text or "current" in text:
#         return datetime.utcnow()

#     text = re.sub(r"[^a-z0-9 ]", "", text)

#     for fmt in ("%b %Y", "%B %Y", "%Y"):
#         try:
#             return datetime.strptime(text, fmt)
#         except:
#             pass

#     return None


# def _calculate_experience_years(experiences):
#     """
#     Calculate total experience in years (supports months).
#     """
#     total_months = 0

#     for exp in experiences:
#         start = _parse_date(exp.get("start_date"))
#         end = _parse_date(exp.get("end_date"))

#         if not start:
#             continue

#         if not end:
#             end = datetime.utcnow()

#         months = (end.year - start.year) * 12 + (end.month - start.month)
#         if months > 0:
#             total_months += months

#     return round(total_months / 12, 2)


# def normalize_cv_data(parsed_cv: dict) -> dict:
#     """
#     Normalize the parsed CV using Gemini:
#     - Clean skill names
#     - Standardize job titles
#     - Format dates
#     - Remove duplicates
#     - Calculate experience_years
#     """

#     prompt = f"""
# Normalize the following CV JSON.

# Rules:
# - Keep the same structure.
# - Standardize job titles and skill names.
# - Standardize dates to YYYY-MM format.
# - Remove duplicates.
# - DO NOT add new keys.
# - Return ONLY JSON.

# CV_JSON:
# {json.dumps(parsed_cv)}
# """

#     response = model.generate_content(prompt)
#     text = response.text

#     try:
#         normalized = json.loads(text)
#     except:
#         start = text.find("{")
#         end = text.rfind("}") + 1
#         try:
#             normalized = json.loads(text[start:end])
#         except:
#             normalized = parsed_cv

#     experiences = normalized.get("experiences", [])
#     normalized["experience_years"] = _calculate_experience_years(experiences)

#     return normalized






import json
from src.api.main_api import model
from datetime import datetime
import re


def _parse_date(text: str):
    if not text:
        return None

    text = text.lower().strip()

    if "present" in text or "current" in text:
        return datetime.utcnow()

    # normalize separators
    text = text.replace("-", " ").replace("–", " ")

    # Jan 2019 / January 2019
    m = re.search(
        r"(jan|feb|mar|apr|may|jun|jul|aug|sep|sept|oct|nov|dec)\s+(\d{4})",
        text
    )
    if m:
        month_map = {
            "jan": 1, "feb": 2, "mar": 3, "apr": 4,
            "may": 5, "jun": 6, "jul": 7, "aug": 8,
            "sep": 9, "sept": 9, "oct": 10,
            "nov": 11, "dec": 12
        }
        return datetime(int(m.group(2)), month_map[m.group(1)], 1)

    # Year only (2019)
    y = re.search(r"\b(\d{4})\b", text)
    if y:
        return datetime(int(y.group(1)), 1, 1)

    return None


# EXPERIENCE CALCULATOR
def _calculate_experience_years(experiences: list) -> float:
    total_months = 0

    for exp in experiences:
        start = _parse_date(exp.get("start_date", ""))
        end = _parse_date(exp.get("end_date", ""))

        if not start:
            continue

        if not end:
            end = datetime.utcnow()

        months = (end.year - start.year) * 12 + (end.month - start.month)
        total_months += max(months, 0)

    return round(total_months / 12, 2)


# NORMALIZER
def normalize_cv_data(parsed_cv: dict) -> dict:
    """
    Normalize CV safely:
    - Let Gemini normalize skills + titles
    - DO NOT allow Gemini to destroy experiences
    - Always calculate experience_years in Python
    """

    original_experiences = parsed_cv.get("experiences", [])

    prompt = f"""
Normalize the following CV JSON.

STRICT RULES:
- Keep the structure EXACTLY the same.
- Normalize ONLY skill names and job titles.
- DO NOT modify, remove, or rewrite "experiences".
- DO NOT invent or delete dates.
- Return ONLY valid JSON.

CV_JSON:
{json.dumps(parsed_cv)}
"""

    response = model.generate_content(prompt)
    text = response.text

    try:
        normalized = json.loads(text)
    except:
        start = text.find("{")
        end = text.rfind("}") + 1
        try:
            normalized = json.loads(text[start:end])
        except:
            normalized = parsed_cv

    normalized["experiences"] = original_experiences

    normalized["experience_years"] = _calculate_experience_years(
        normalized.get("experiences", [])
    )

    print(
        "[DEBUG] Experience years calculated:",
        normalized["experience_years"]
    )

    return normalized
