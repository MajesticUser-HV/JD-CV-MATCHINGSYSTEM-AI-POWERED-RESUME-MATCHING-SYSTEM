import re
from typing import List, Dict

SKILL_SYNONYMS = {
    "python": "PYTHON",
    "py": "PYTHON",
    "django": "DJANGO",
    "rest api": "REST API",
    "restful api": "REST API",
    "machine learning": "ML",
    "ml": "ML",
    "ai": "AI",
    "aws": "AWS",
    "amazon web services": "AWS",
    "sql": "SQL",
    "postgres": "POSTGRESQL",
    "postgresql": "POSTGRESQL",
    "docker": "DOCKER",
    "kubernetes": "KUBERNETES",
    "k8s": "KUBERNETES",
}

EDU_SYNONYMS = {
    "bachelors": "BACHELORS",
    "bachelor's": "BACHELORS",
    "btech": "BTECH",
    "b.tech": "BTECH",
    "mtech": "MTECH",
    "m.tech": "MTECH",
    "masters": "MASTERS",
    "be": "BTECH",
    "b.e": "BTECH",
    "computer science": "COMPUTER SCIENCE",
    "cs": "COMPUTER SCIENCE",
}

TITLE_SYNONYMS = {
    "software engineer": "SOFTWARE ENGINEER",
    "backend engineer": "BACKEND ENGINEER",
    "python developer": "PYTHON DEVELOPER",
    "senior python developer": "SR PYTHON DEVELOPER",
    "machine learning engineer": "ML ENGINEER",
    "data scientist": "DATA SCIENTIST",
}

LOCATION_MAP = {
    "bangalore": "BANGALORE",
    "bengaluru": "BANGALORE",
    "remote": "REMOTE",
    "hybrid": "HYBRID",
    "onsite": "ONSITE",
}

def normalize_skill(skill: str) -> str:
    """Normalize a single skill using SKILL_SYNONYMS."""
    s = skill.lower().strip()
    return SKILL_SYNONYMS.get(s, skill.upper())


def normalize_skills(skills: List[str]) -> List[str]:
    """Normalize a list of skills."""
    normalized = []
    for s in skills:
        cleaned = s.lower().strip()
        normalized.append(SKILL_SYNONYMS.get(cleaned, s.upper()))
    return list(set(normalized))  # remove duplicates


def normalize_title(title: str) -> str:
    """Normalize job title."""
    if not title:
        return None

    t = title.lower().strip()
    return TITLE_SYNONYMS.get(t, title.upper())


def normalize_education(edu_list: List[str]) -> List[str]:
    """Normalize education entries."""
    norm_list = []
    for e in edu_list:
        cleaned = e.lower().strip()
        norm_list.append(EDU_SYNONYMS.get(cleaned, e.upper()))
    return norm_list


def normalize_location(location: str) -> str:
    if not location:
        return None

    loc = location.lower().strip()
    return LOCATION_MAP.get(loc, location.upper())


def normalize_jd(jd_data: Dict) -> Dict:
    """
    Takes parsed JD JSON and normalizes:
    - title
    - skills
    - education
    - location
    """

    jd_data["job_title"] = normalize_title(jd_data.get("job_title"))
    jd_data["must_have_skills"] = normalize_skills(jd_data.get("must_have_skills", []))
    jd_data["good_to_have_skills"] = normalize_skills(jd_data.get("good_to_have_skills", []))
    jd_data["education_requirements"] = normalize_education(jd_data.get("education_requirements", []))
    jd_data["job_location"] = normalize_location(jd_data.get("job_location"))

    return jd_data
