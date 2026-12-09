import re
from typing import List, Dict, Any

def _norm(text: str):
    return text.lower().strip() if text else ""


def filter_by_location(results: List[Dict], allowed_locations: List[str]):
    """
    Keep items whose location is in allowed_locations.
    allowed_locations = ["bangalore", "remote", "hybrid"]
    """
    if not allowed_locations:
        return results  # no filtering

    allowed = [_norm(l) for l in allowed_locations]

    filtered = []

    for r in results:
        loc = _norm(r["metadata"].get("location", ""))
        if loc in allowed:
            filtered.append(r)

    return filtered

def filter_by_experience(results: List[Dict], min_exp: int, max_exp: int = None):
    """
    Example:
        min_exp = 2
        max_exp = 5
    Only keep CVs whose experience range fits inside.
    """

    if min_exp is None and max_exp is None:
        return results

    filtered = []

    for r in results:
        exp = r["metadata"].get("experience_years", 0)

        if isinstance(exp, str):
            # convert "3 years" -> 3
            match = re.search(r"(\d+)", exp)
            exp = int(match.group(1)) if match else 0

        # Apply filters
        if exp < min_exp:
            continue
        if max_exp is not None and exp > max_exp:
            continue

        filtered.append(r)

    return filtered

def filter_by_education(results: List[Dict], required_degrees: List[str]):
    if not required_degrees:
        return results

    required = [_norm(d) for d in required_degrees]

    filtered = []

    for r in results:
        degrees = r["metadata"].get("education", [])
        degrees = [_norm(d) for d in degrees]

        if any(d in degrees for d in required):
            filtered.append(r)

    return filtered

def filter_by_skill_match(results: List[Dict], required_skills: List[str], min_match_percent: float = 0):
    """
    Only keep items that match at least X% of required skills.
    """
    if not required_skills or min_match_percent <= 0:
        return results

    required_norm = [_norm(s) for s in required_skills]

    filtered = []

    for r in results:
        candidate_skills = r["metadata"].get("skills", [])
        candidate_norm = [_norm(s) for s in candidate_skills]

        matches = sum(1 for s in required_norm if s in candidate_norm)

        match_percent = (matches / len(required_norm)) * 100

        if match_percent >= min_match_percent:
            filtered.append(r)

    return filtered

def apply_all_filters(
    results: List[Dict],
    location: List[str] = None,
    min_exp: int = None,
    max_exp: int = None,
    required_degrees: List[str] = None,
    required_skills: List[str] = None,
    min_skill_match_percent: float = 0,
):
    """
    Applies all filtering steps in a clean sequence.
    """

    filtered = results

    filtered = filter_by_location(filtered, location)
    filtered = filter_by_experience(filtered, min_exp, max_exp)
    filtered = filter_by_education(filtered, required_degrees)
    filtered = filter_by_skill_match(filtered, required_skills, min_skill_match_percent)

    return filtered
