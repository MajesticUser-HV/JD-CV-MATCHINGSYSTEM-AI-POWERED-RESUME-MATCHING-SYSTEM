# from src.jd_pipeline.jd_embedding import generate_jd_embedding
# from src.index_search import VectorSearch
# from src.filters import (
#     apply_all_filters,
#     hard_reject_by_location,
#     hard_reject_by_work_mode,
#     assign_decision_bucket
# )
# from src.ranking.reranker import rerank


# def evaluate_experience(jd_json, cv_json):
#     jd_exp = jd_json.get("experience_required", 0)
#     cv_exp = cv_json.get("experience_years", 0)

#     return {
#         "required": jd_exp,
#         "candidate": cv_exp,
#         "matched": cv_exp >= jd_exp
#     }


# def match_jd_to_cvs(jd_json: dict, top_k: int = 5):
#     embedding = generate_jd_embedding(jd_json)
#     if not embedding:
#         raise ValueError("JD embedding is empty")

#     searcher = VectorSearch(class_name="CV")
#     raw_results = searcher.search(embedding, top_k=top_k)

#     mandatory_skills = set(
#         s.lower().strip()
#         for s in jd_json.get("mandatory_skills", [])
#         if isinstance(s, str)
#     )

#     if not mandatory_skills:
#         mandatory_skills = set(
#             s.lower().strip()
#             for s in jd_json.get("skills", [])
#             if isinstance(s, str)
#         )

#     explained = []

#     # STEP 1: Explain all CVs
#     for r in raw_results:
#         cv = r["metadata"]
#         cv_skills = set(s.lower().strip() for s in cv.get("skills", []))

#         matched = sorted(mandatory_skills & cv_skills)
#         missing = sorted(mandatory_skills - cv_skills)

#         explained.append({
#             "name": cv.get("name", "Unknown"),
#             "score": min(round(r["score"] * 10, 2), 100),
#             "matched_skills": matched,
#             "missing_skills": missing,
#             "experience": evaluate_experience(jd_json, cv),
#             "metadata": cv,
#             "hard_fail": False
#         })

#     # STEP 2: HARD REJECTS
#     passed, rejected_loc = hard_reject_by_location(
#         explained, jd_json.get("location")
#     )

#     passed, rejected_mode = hard_reject_by_work_mode(
#         passed, jd_json.get("work_mode")
#     )

#     rejected = rejected_loc + rejected_mode

#     for r in rejected:
#         r["hard_fail"] = True

#     # STEP 3: SOFT FILTERS
#     passed = apply_all_filters(
#         passed,
#         min_exp=jd_json.get("experience_required", 0),
#         required_skills=list(mandatory_skills),
#         min_skill_match_percent=0
#     )

#     # STEP 4: RERANK
#     passed = rerank(passed, jd_json)

#     passed_names = {r["name"] for r in passed}

#     # STEP 5: DECISION BUCKETS
#     for r in explained:
#         if r["name"] in passed_names:
#             final_score = next(
#                 (p["final_score"] for p in passed if p["name"] == r["name"]), 0
#             )
#             r["final_score"] = final_score
#             r["decision"] = assign_decision_bucket(final_score, False)
#         else:
#             r["final_score"] = r.get("score", 0)
#             # r["decision"] = assign_decision_bucket(r["final_score"], True)
#             r["decision"] = assign_decision_bucket(r["final_score"],r.get("hard_fail", False))

#     return explained




from src.jd_pipeline.jd_embedding import generate_jd_embedding
from src.index_search import VectorSearch
from src.filters import (
    apply_all_filters,
    hard_reject_by_location,
    hard_reject_by_work_mode,
    assign_decision_bucket
)
from src.ranking.reranker import rerank


def evaluate_experience(jd_json, cv_json):
    jd_exp = jd_json.get("experience_required", 0)
    cv_exp = cv_json.get("experience_years", 0)

    return {
        "required": jd_exp,
        "candidate": cv_exp,
        "matched": cv_exp >= jd_exp
    }


def match_jd_to_cvs(jd_json: dict, top_k: int = 5):
    embedding = generate_jd_embedding(jd_json)
    if not embedding:
        raise ValueError("JD embedding is empty")

    searcher = VectorSearch(class_name="CV")
    raw_results = searcher.search(embedding, top_k=top_k)

    mandatory_skills = set(
        s.lower().strip()
        for s in jd_json.get("mandatory_skills", [])
        if isinstance(s, str)
    )

    if not mandatory_skills:
        mandatory_skills = set(
            s.lower().strip()
            for s in jd_json.get("skills", [])
            if isinstance(s, str)
        )

    explained = []


    # STEP 1: Explain ALL CVs (NO DROPPING)
    for r in raw_results:
        cv = r.get("metadata", {})
        cv_skills = set(s.lower().strip() for s in cv.get("skills", []))

        matched = sorted(mandatory_skills & cv_skills)
        missing = sorted(mandatory_skills - cv_skills)

        explained.append({
            "name": cv.get("name", "Unknown"),
            "score": min(round(r["score"] * 100, 2), 100),
            "matched_skills": matched,
            "missing_skills": missing,
            "experience": evaluate_experience(jd_json, cv),
            "metadata": cv,
            "hard_fail": False
        })


    # STEP 2: HARD FILTERS (LOCATION / MODE)
    passed, rejected_loc = hard_reject_by_location(
        explained, jd_json.get("location")
    )

    passed, rejected_mode = hard_reject_by_work_mode(
        passed, jd_json.get("work_mode")
    )

    rejected = rejected_loc + rejected_mode

    for r in rejected:
        r["hard_fail"] = True

    # STEP 3: SOFT FILTERS (SKILLS / EXPERIENCE)
    passed = apply_all_filters(
        passed,
        min_exp=jd_json.get("experience_required", 0),
        required_skills=list(mandatory_skills),
        min_skill_match_percent=0
    )

    # STEP 4: RERANK (FIXED WEIGHTS)
    passed = rerank(passed, jd_json)

    passed_names = {r["name"] for r in passed}

    # STEP 5: FINAL DECISION BUCKETS
    for r in explained:
        if r["name"] in passed_names:
            final_score = next(
                (p["final_score"] for p in passed if p["name"] == r["name"]),
                r.get("score", 0)
            )
            r["final_score"] = final_score
            r["decision"] = assign_decision_bucket(final_score, False)
        else:
            r["final_score"] = r.get("score", 0)
            r["decision"] = assign_decision_bucket(
                r["final_score"],
                r.get("hard_fail", False)
            )

    return explained
