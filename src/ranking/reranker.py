def rerank(results: list, jd_json: dict) -> list:
    """
    Final ranking logic combining:
    - Semantic similarity (vector score)
    - Mandatory skill match
    - Experience match

    Output:
    - Adds `final_score` to each CV
    - Returns sorted list (best CV first)
    """

    reranked = []

    mandatory_skills = set(
        s.lower().strip()
        for s in jd_json.get("mandatory_skills", [])
        if isinstance(s, str)
    )

    exp_required = jd_json.get("experience_required", 0)

    for r in results:
        cv = r.get("metadata", {})
        
        vector_score = min(r.get("score", 0), 100) / 100

        cv_skills = set(
            s.lower().strip()
            for s in cv.get("skills", [])
            if isinstance(s, str)
        )

        if mandatory_skills:
            matched = len(mandatory_skills & cv_skills)
            skill_score = matched / len(mandatory_skills)
        else:
            skill_score = 1.0

        skill_score = min(skill_score, 1.0)

        cv_exp = cv.get("experience_years", 0)

        if exp_required > 0:
            experience_score = min(cv_exp / exp_required, 1.0)
        else:
            experience_score = 1.0

        final_score = (
            0.4 * vector_score +
            0.4 * skill_score +
            0.2 * experience_score
        )

        r["final_score"] = round(min(max(final_score * 100, 0), 100), 2)

        reranked.append(r)

    reranked.sort(key=lambda x: x["final_score"], reverse=True)

    return reranked
