# import json
# import os
# from datetime import datetime
# from typing import Dict, List

# DEFAULT_FEEDBACK_DIR = os.getenv(
#     "FEEDBACK_DIR",
#     os.path.join(os.getcwd(), "feedback_data")
# )

# os.makedirs(DEFAULT_FEEDBACK_DIR, exist_ok=True)


# def _safe_filename(name: str) -> str:
#     """
#     Convert candidate name into safe filename.
#     Example: 'Vigneshwaran H' -> 'vigneshwaran_h.json'
#     """
#     name = name.lower().strip()
#     name = name.replace(" ", "_")
#     name = "".join(c for c in name if c.isalnum() or c == "_")
#     return f"{name}.json"


# def _feedback_file_path(candidate_name: str) -> str:
#     return os.path.join(DEFAULT_FEEDBACK_DIR, _safe_filename(candidate_name))


# def add_feedback(
#     jd_id: str,
#     cv_id: str,
#     candidate_name: str,
#     decision: str,
#     final_score: float,
#     rating: int = None,
#     comment: str = ""
# ) -> Dict:
#     """
#     Store feedback PER candidate (one JSON per resume).
#     """

#     entry = {
#         "jd_id": jd_id,
#         "cv_id": cv_id,
#         "candidate_name": candidate_name,
#         "decision": decision,
#         "final_score": final_score,
#         "rating": rating,
#         "comment": comment,
#         "timestamp": datetime.utcnow().isoformat()
#     }

#     file_path = _feedback_file_path(candidate_name)

#     with open(file_path, "w", encoding="utf-8") as f:
#         json.dump(entry, f, indent=2)

#     return entry


# def get_feedback_for_candidate(candidate_name: str) -> Dict:
#     file_path = _feedback_file_path(candidate_name)

#     if not os.path.exists(file_path):
#         return {}

#     with open(file_path, "r", encoding="utf-8") as f:
#         return json.load(f)


# def get_all_feedback() -> List[Dict]:
#     feedback = []

#     for file in os.listdir(DEFAULT_FEEDBACK_DIR):
#         if file.endswith(".json"):
#             with open(os.path.join(DEFAULT_FEEDBACK_DIR, file), "r", encoding="utf-8") as f:
#                 feedback.append(json.load(f))

#     return feedback



import json
import os
from datetime import datetime
from typing import Dict

DEFAULT_FEEDBACK_DIR = os.getenv(
    "FEEDBACK_DIR",
    os.path.join(os.getcwd(), "feedback_data")
)

os.makedirs(DEFAULT_FEEDBACK_DIR, exist_ok=True)


def _safe_filename(name: str) -> str:
    name = name.lower().strip()
    name = name.replace(" ", "_")
    name = "".join(c for c in name if c.isalnum() or c == "_")
    return f"{name}.json"


def add_feedback(
    candidate_name: str,
    decision: str,
    final_score: float,
    rating: int = None,
    comment: str = "",
    jd_id: str = "",
    cv_id: str = "",
    jd_title: str = ""
) -> Dict:
    """
    Backward-compatible feedback writer.
    Supports BOTH old and new Streamlit calls.
    """

    entry = {
        "candidate_name": candidate_name,
        "decision": decision,
        "final_score": final_score,
        "rating": rating,
        "comment": comment,
        "jd_id": jd_id or jd_title,
        "cv_id": cv_id,
        "timestamp": datetime.utcnow().isoformat()
    }

    file_path = os.path.join(
        DEFAULT_FEEDBACK_DIR,
        _safe_filename(candidate_name)
    )

    with open(file_path, "w", encoding="utf-8") as f:
        json.dump(entry, f, indent=2)

    return entry
