import os
import json
import pytest

from src.matching.jd_to_cv_matcher import match_jd_to_cvs

def test_jd_to_cv_matching():
    jd_json_path = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\JD_json"

    assert os.path.exists(jd_json_path), "JD JSON file not found"

    with open(jd_json_path, "r", encoding="utf-8") as f:
        jd_json = json.load(f)

    assert isinstance(jd_json, dict)
    assert jd_json.get("job_title") or jd_json.get("skills")

    results = match_jd_to_cvs(jd_json, top_k=10)

    assert isinstance(results, list)

    if not results:
        pytest.skip("No CVs found in Weaviate to match")

    print("\nTop CV Matches:")
    for r in results:
        print(f"\nName: {r['name']}")
        print(f"Final Score: {r['score']} %")
        print("Matched Skills:", r.get("matched_skills", []))
        print("Missing Skills:", r.get("missing_skills", []))

        exp = r.get("experience", {})
        print("Experience:")
        print(f"  Required: {exp.get('required', 0)} years")
        print(f"  Candidate: {exp.get('candidate', 0)} years")
        print(f"  Matched: {'YES' if exp.get('matched') else 'NO'}")
