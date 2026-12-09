import re
from typing import List, Dict, Tuple


def _norm(text: str) -> str:
    return text.lower().strip() if text else ""


# HARD REJECTS

def hard_reject_by_location(
    results: List[Dict],
    jd_location: str
) -> Tuple[List[Dict], List[Dict]]:
    """
    Split CVs into passed and rejected based on location.
    """
    if not jd_location:
        return results, []

    passed, rejected = [], []

    for r in results:
        cv_loc = _norm(r.get("metadata", {}).get("location", ""))
        if cv_loc == _norm(jd_location):
            passed.append(r)
        else:
            rejected.append(r)

    return passed, rejected


def hard_reject_by_work_mode(
    results: List[Dict],
    jd_work_mode: str
) -> Tuple[List[Dict], List[Dict]]:
    """
    Split CVs into passed and rejected based on work mode.
    """
    if not jd_work_mode:
        return results, []

    passed, rejected = [], []

    for r in results:
        cv_mode = _norm(r.get("metadata", {}).get("work_mode", ""))
        if cv_mode == _norm(jd_work_mode):
            passed.append(r)
        else:
            rejected.append(r)

    return passed, rejected


# SOFT FILTERS 

def filter_by_experience(
    results: List[Dict],
    min_exp: int,
    max_exp: int = None
):
    filtered = []

    for r in results:
        exp = r.get("metadata", {}).get("experience_years", 0)

        if isinstance(exp, str):
            m = re.search(r"(\d+)", exp)
            exp = int(m.group(1)) if m else 0

        if exp < min_exp:
            continue
        if max_exp is not None and exp > max_exp:
            continue

        filtered.append(r)

    return filtered


def filter_by_skill_match(
    results: List[Dict],
    required_skills: List[str],
    min_match_percent: float
):
    if not required_skills or min_match_percent <= 0:
        return results

    required = [_norm(s) for s in required_skills]
    filtered = []

    for r in results:
        skills = [_norm(s) for s in r.get("metadata", {}).get("skills", [])]
        matches = sum(1 for s in required if s in skills)
        percent = (matches / len(required)) * 100

        if percent >= min_match_percent:
            filtered.append(r)

    return filtered


def apply_all_filters(
    results: List[Dict],
    min_exp: int,
    required_skills: List[str],
    min_skill_match_percent: float
):
    results = filter_by_experience(results, min_exp)
    results = filter_by_skill_match(results, required_skills, min_skill_match_percent)
    return results


# DECISION

def assign_decision_bucket(
    score: float,
    hard_fail: bool
) -> str:
    if hard_fail:
        return "REJECT"
    if score >= 70:
        return "SHORTLIST"
    if score >= 40:
        return "REVIEW"
    return "REJECT"
