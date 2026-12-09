import sys, os, json

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(ROOT)

from src.jd_pipeline.jd_utils import extract_text
from src.jd_pipeline.jd_parser import parse_jd
from src.jd_pipeline.jd_embedding import generate_jd_embedding
from src.index_builder import VectorStore
from src.index_search import VectorSearch
from src.filters import apply_all_filters


def test_full_jd_pipeline():
    jd_pdf = r"C:\Users\vigne\Desktop\sample-job-description.pdf"

    assert os.path.exists(jd_pdf), "JD PDF not found"

    raw_text = extract_text(jd_pdf)
    assert raw_text, "JD text extraction failed"

    jd_data = parse_jd(raw_text)
    assert isinstance(jd_data, dict), "JD parsing failed"

    if not jd_data.get("job_title") and not jd_data.get("sections"):
        return

    # SAVE JD JSON ONCE
    os.makedirs("jd_json", exist_ok=True)
    jd_json_path = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\JD_json"

    with open(jd_json_path, "w", encoding="utf-8") as f:
        json.dump(jd_data, f, indent=2, ensure_ascii=False)

    print(f"\nJD JSON saved at: {jd_json_path}")

    embedding = generate_jd_embedding(jd_data)
    assert embedding, "JD embedding failed"

    store = VectorStore(embedding_size=len(embedding), class_name="JD_TEST")

    store.add_item(
        embedding,
        meta={
            "id": "jd_test_001",
            "job_title": jd_data.get("job_title", ""),
            "raw_json": jd_data,
            "location": "bangalore",
            "experience_years": 2,
            "education": ["btech"],
            "skills": jd_data.get("skills", []),
        }
    )

    searcher = VectorSearch(class_name="JD_TEST")
    results = searcher.search(embedding, top_k=5)

    assert isinstance(results, list), "Search did not return a list"

    filtered = apply_all_filters(
        results,
        location=["bangalore"],
        min_exp=1,
        max_exp=4,
        required_degrees=["btech"],
        required_skills=["python"],
        min_skill_match_percent=20
    )

    assert isinstance(filtered, list), "Filtering failed"
