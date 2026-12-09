import json
from src.matching.jd_to_cv_matcher import match_jd_to_cvs
from src.jd_pipeline.jd_parser import parse_jd
from src.jd_pipeline.jd_utils import extract_text


def test_jd_to_cv_matching():

    jd_pdf = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\src\data\sample_jds\sample-job-description.pdf"

    raw_text = extract_text(jd_pdf)
    jd_json = parse_jd(raw_text)

    assert "job_title" in jd_json, "JD parsing failed"
    assert len(jd_json.get("sections", {})) > 0, "JD sections missing"

    results = match_jd_to_cvs(jd_json, top_k=3)
    
    print("\nTop CV Matches:")
    for idx, r in enumerate(results):
        print(f"{idx+1}. {r['name']} — {r['score']}")

    assert isinstance(results, list)
    assert len(results) > 0, "No CVs returned"

    first = results[0]
    assert "metadata" in first
    assert "cv_json" in first["metadata"]
    assert "cv_embedding" in first["metadata"]

    print("\nJD -> CV Matching Test Passed\n")

if __name__ == "__main__":
    test_jd_to_cv_matching()
