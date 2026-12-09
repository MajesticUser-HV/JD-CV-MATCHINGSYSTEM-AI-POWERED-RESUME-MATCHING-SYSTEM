import json
from src.api.main_api import model


def normalize_cv_data(parsed_cv: dict) -> dict:
    """
    Normalize the parsed CV using Gemini:
    - Clean skill names
    - Standardize job titles
    - Format dates
    - Remove duplicates
    """

    prompt = f"""
Normalize the following CV JSON.

Rules:
- Keep the same structure.
- Standardize job titles and skill names.
- Standardize dates to YYYY-MM format.
- Remove duplicates.
- DO NOT add new keys.
- Return ONLY JSON.

CV_JSON:
{json.dumps(parsed_cv)}
"""

    response = model.generate_content(prompt)
    text = response.text

    try:
        return json.loads(text)
    except:
        start = text.find("{")
        end = text.rfind("}") + 1
        try:
            return json.loads(text[start:end])
        except:
            return parsed_cv   # fallback → return original
