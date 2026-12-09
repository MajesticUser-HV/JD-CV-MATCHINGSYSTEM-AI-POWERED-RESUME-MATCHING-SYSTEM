# import os
# import json
# import pytest
# from datetime import datetime

# from src.CV_pipeline.cv_parser import parse_cv
# from src.CV_pipeline.cv_normalize import normalize_cv_data
# from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
# from src.index_builder import VectorStore
# from src.index_search import VectorSearch


# def calculate_experience_years(experiences):
#     total_months = 0

#     for exp in experiences:
#         start = exp.get("start_date")
#         end = exp.get("end_date")

#         if not start:
#             continue

#         try:
#             start_dt = datetime.strptime(start, "%Y-%m")
#         except Exception:
#             continue

#         if not end or end.lower() == "present":
#             end_dt = datetime.now()
#         else:
#             try:
#                 end_dt = datetime.strptime(end, "%Y-%m")
#             except Exception:
#                 end_dt = datetime.now()

#         months = (end_dt.year - start_dt.year) * 12 + (end_dt.month - start_dt.month)
#         total_months += max(months, 0)

#     return round(total_months / 12, 1)


# def test_full_cv_pipeline():
#     cv_pdfs = [
#         r"C:\Users\vigne\Desktop\Aryan_s+Resume-3.pdf",
#     ]

#     output_dir = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\src\cv json"
#     os.makedirs(output_dir, exist_ok=True)

#     store = VectorStore(embedding_size=768, class_name="CV")
#     last_embedding = None

#     for idx, pdf_path in enumerate(cv_pdfs, start=1):
#         assert os.path.exists(pdf_path), f"CV PDF not found: {pdf_path}"

#         parsed = parse_cv(pdf_path)
#         assert isinstance(parsed, dict)
#         assert "name" in parsed

#         normalized = normalize_cv_data(parsed)
#         assert isinstance(normalized, dict)

#         normalized["experience_years"] = calculate_experience_years(
#             normalized.get("experiences", [])
#         )

#         json_path = os.path.join(output_dir, f"cv_{idx}.json")
#         with open(json_path, "w", encoding="utf-8") as f:
#             json.dump(normalized, f, indent=2, ensure_ascii=False)

#         print(f"\nCV JSON saved at: {json_path}")

#         text = build_embedding_text(normalized)
#         assert len(text) > 10

#         embedding = get_cv_embedding(text)
#         assert len(embedding) == 768

#         last_embedding = embedding

#         store.add_item(
#             embedding,
#             meta={
#                 "cv_id": f"cv_test_{idx}",
#                 "job_title": normalized.get("current_role", ""),
#                 "raw_json": normalized,
#                 "cv_json": normalized,
#                 "name": normalized.get("name", ""),
#                 "skills": normalized.get("skills", []),
#             }
#         )

#     searcher = VectorSearch(class_name="CV")
#     results = searcher.search(last_embedding, top_k=5)

#     if not results:
#         pytest.skip("No CVs found in Weaviate")

#     first = results[0]
#     assert "metadata" in first
#     assert isinstance(first["metadata"], dict)
#     assert "name" in first["metadata"]

#     print("\nFULL CV PIPELINE TEST PASSED")


import os
import json
import pytest
from datetime import datetime

from src.CV_pipeline.cv_parser import parse_cv
from src.CV_pipeline.cv_normalize import normalize_cv_data
from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
from src.index_builder import VectorStore
from src.index_search import VectorSearch


def calculate_experience_years(experiences):
    total_months = 0

    for exp in experiences:
        start = exp.get("start_date")
        end = exp.get("end_date")

        if not start:
            continue

        try:
            start_dt = datetime.strptime(start, "%Y-%m")
        except Exception:
            continue

        if not end or end.lower() == "present":
            end_dt = datetime.now()
        else:
            try:
                end_dt = datetime.strptime(end, "%Y-%m")
            except Exception:
                end_dt = datetime.now()

        months = (end_dt.year - start_dt.year) * 12 + (end_dt.month - start_dt.month)
        total_months += max(months, 0)

    return round(total_months / 12, 1)


def test_full_cv_pipeline():
    # ONLY FOLDER PATH 
    cv_folder = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\data\CV'S"

    assert os.path.isdir(cv_folder), "CV folder not found"

    # AUTO LOAD ALL PDF FILES
    cv_pdfs = [
        os.path.join(cv_folder, f)
        for f in os.listdir(cv_folder)
        if f.lower().endswith(".pdf")
    ]

    assert cv_pdfs, "No CV PDFs found in folder"

    output_dir = r"C:\Users\vigne\PycharmProjects\pythonProject1\newgit\RDJD2CVMatcher\CV_json"
    os.makedirs(output_dir, exist_ok=True)

    store = VectorStore(embedding_size=768, class_name="CV")
    last_embedding = None

    for idx, pdf_path in enumerate(cv_pdfs, start=1):
        assert os.path.exists(pdf_path), f"CV PDF not found: {pdf_path}"

        parsed = parse_cv(pdf_path)
        assert isinstance(parsed, dict)
        assert "name" in parsed

        normalized = normalize_cv_data(parsed)
        assert isinstance(normalized, dict)

        normalized["experience_years"] = calculate_experience_years(
            normalized.get("experiences", [])
        )

        # JSON FILE NAME BASED ON CV NAME
        base_name = os.path.splitext(os.path.basename(pdf_path))[0]
        json_path = os.path.join(output_dir, f"{base_name}.json")

        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(normalized, f, indent=2, ensure_ascii=False)

        print(f"\nCV JSON saved at: {json_path}")

        text = build_embedding_text(normalized)
        assert len(text) > 10

        embedding = get_cv_embedding(text)
        assert len(embedding) == 768

        last_embedding = embedding

        store.add_item(
            embedding,
            meta={
                "cv_id": f"cv_test_{idx}",
                "job_title": normalized.get("current_role", ""),
                "raw_json": normalized,
                "cv_json": normalized,
                "name": normalized.get("name", ""),
                "skills": normalized.get("skills", []),
            }
        )

    searcher = VectorSearch(class_name="CV")
    results = searcher.search(last_embedding, top_k=5)

    if not results:
        pytest.skip("No CVs found in Weaviate")

    first = results[0]
    assert "metadata" in first
    assert isinstance(first["metadata"], dict)
    assert "name" in first["metadata"]

    print("\nFULL CV PIPELINE TEST PASSED")
