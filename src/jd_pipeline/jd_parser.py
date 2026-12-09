from dotenv import load_dotenv
import os
import google.generativeai as genai
import json
from src.jd_pipeline.jd_utils import clean_text
from src.jd_pipeline.jd_skill_extractor import extract_jd_skills
from src.jd_pipeline.jd_experience_extractor import extract_jd_experience

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

genai.configure(api_key=API_KEY)

STRICT_JD_PROMPT = """
You are an AI system that extracts ALL SECTIONS from any Job Description (JD) EXACTLY as they appear.

STRICT RULES (MANDATORY):
1. DO NOT summarize, paraphrase, shorten, merge lines, remove bullets, or remove punctuation.
2. Extract EVERY section heading and its EXACT content as-is.
3. Preserve the original order of sections.
4. If content under a heading contains bullets, return it as an array of strings (each bullet EXACTLY as-is).
5. If content is a paragraph, return it as a single string (preserve internal newlines).
6. If multiple headings have the same name, append "(2)", "(3)" etc.
7. If ANY unlabeled text blocks (paragraphs with no heading) appear, store them in "unlabeled_sections" preserving order.
8. Extract job_title only if:
   - It appears under headings like "Job Title:", OR
   - The first non-empty line looks like a title (less than 7 words, NOT a paragraph)
   Otherwise set job_title = "" (DO NOT guess).
9. DO NOT invent or hallucinate any section names.
10. Output MUST be valid JSON only.

OUTPUT FORMAT:

{
  "job_title": "<exact or empty>",
  "sections": {
      "<Exact Heading 1>": "<paragraph>" OR ["bullet1", "bullet2"],
      "<Exact Heading 2>": "...",
      ...
  },
  "unlabeled_sections": [
      {"index": 1, "text": "<exact text>"},
      {"index": 2, "text": "<exact text>"}
  ],
  "raw_text": "<full extracted PDF text>",
  "suggested_mappings": {
      "Responsibilities": ["<heading1>"],
      "Skills": ["<headingX>"],
      "Qualifications": ["<headingY>"]
  }
}

Now extract ALL sections from this JD EXACTLY as-is:
"""

def parse_jd(text: str) -> dict:
    """
    Parses JD into full structured JSON using STRICT extraction mode.
    Ensures:
    - No missed sections
    - No summarization
    - Exact preservation of content
    + Extracts job-relevant skills
    + Extracts mandatory & optional skills
    + Extracts required experience (years)
    """

    full_text = clean_text(text)

    model = genai.GenerativeModel(
        model_name="gemini-2.5-flash",
        generation_config={"response_mime_type": "application/json"}
    )

    # STEP 1: Strict JD structure extraction (SAFE)
    try:
        response = model.generate_content(STRICT_JD_PROMPT + full_text)
        jd_data = json.loads(response.text)

    except Exception as e:
        print("ERROR: Gemini strict JD parsing failed:", e)

        jd_data = {
            "job_title": "",
            "sections": {},
            "unlabeled_sections": [],
            "raw_text": full_text,
            "suggested_mappings": {}
        }

    # Ensure required keys
    jd_data.setdefault("job_title", "")
    jd_data.setdefault("sections", {})
    jd_data.setdefault("unlabeled_sections", [])
    jd_data.setdefault("raw_text", full_text)
    jd_data.setdefault("suggested_mappings", {})

    # STEP 2: Skill extraction (ALWAYS WORKS)
    skill_data = extract_jd_skills(jd_data["raw_text"])

    jd_data["skills"] = skill_data.get("skills", [])
    jd_data["mandatory_skills"] = skill_data.get("mandatory_skills", [])
    jd_data["optional_skills"] = skill_data.get("optional_skills", [])

    # STEP 3: Experience extraction (ALWAYS WORKS)
    jd_data["experience_required"] = extract_jd_experience(jd_data["raw_text"])

    return jd_data

