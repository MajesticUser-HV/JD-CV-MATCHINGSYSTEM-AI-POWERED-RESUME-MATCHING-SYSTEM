import json
import google.generativeai as genai

SKILL_PROMPT = """
Extract job-relevant skills from the job description.

Rules:
- Return JSON with keys:
  - skills
  - mandatory_skills
  - optional_skills
- skills = all technical/domain skills
- mandatory_skills = required / must-have skills
- optional_skills = preferred / nice-to-have skills
- Each item must be a single skill keyword or short phrase
- No sentences
- No explanations
- Do NOT include soft skills

Examples:
Software JD:
skills: Python, Django, REST API, Docker
mandatory_skills: Python, Django, REST API
optional_skills: Docker, AWS

HR JD:
skills: Payroll, ATS, Labor Law
mandatory_skills: Payroll, Labor Law
optional_skills: ATS

Job Description:
"""

def extract_jd_skills(jd_text: str) -> dict:
    try:
        model = genai.GenerativeModel(
            model_name="gemini-2.5-flash",
            generation_config={"response_mime_type": "application/json"}
        )

        response = model.generate_content(SKILL_PROMPT + jd_text)
        data = json.loads(response.text)

        return {
            "skills": [
                s.strip().lower()
                for s in data.get("skills", [])
                if isinstance(s, str)
            ],
            "mandatory_skills": [
                s.strip().lower()
                for s in data.get("mandatory_skills", [])
                if isinstance(s, str)
            ],
            "optional_skills": [
                s.strip().lower()
                for s in data.get("optional_skills", [])
                if isinstance(s, str)
            ]
        }

    except Exception as e:
        print("JD skill extraction failed:", e)
        return {
            "skills": [],
            "mandatory_skills": [],
            "optional_skills": []
        }
