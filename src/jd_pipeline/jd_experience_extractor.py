import json
import google.generativeai as genai

EXPERIENCE_PROMPT = """
Extract the MINIMUM required years of experience from the job description.

Rules:
- Return JSON with key "experience_required"
- Value must be a NUMBER (integer)
- If range exists (e.g. 3–5 years), return the MINIMUM
- If "freshers" or "0-1 years", return 0
- If experience not mentioned, return 0

Job Description:
"""

def extract_jd_experience(jd_text: str) -> int:
    try:
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            generation_config={"response_mime_type": "application/json"}
        )

        response = model.generate_content(EXPERIENCE_PROMPT + jd_text)
        data = json.loads(response.text)

        return int(data.get("experience_required", 0))

    except Exception as e:
        print("JD experience extraction failed:", e)
        return 0
