import json
from sentence_transformers import SentenceTransformer

# Load HuggingFace embedding model (FREE)
embedding_model = SentenceTransformer("all-mpnet-base-v2")


def build_embedding_text(cv_json: dict) -> str:
    """
    Convert normalized CV JSON into a clean text string
    for generating embeddings.
    
    This is simple and effective: concatenate meaningful fields.
    """
    text_parts = []

    # Basic fields
    if cv_json.get("name"):
        text_parts.append(cv_json["name"])
    
    if cv_json.get("email"):
        text_parts.append(cv_json["email"])
    
    if cv_json.get("phone"):
        text_parts.append(cv_json["phone"])

    if cv_json.get("skills"):
        text_parts.append("Skills: " + ", ".join(cv_json["skills"]))

    # Experiences
    experiences = cv_json.get("experiences", [])
    for exp in experiences:
        company = exp.get("company", "")
        title = exp.get("title", "")
        desc = exp.get("description", "")

        exp_text = f"{title} at {company}. {desc}"
        text_parts.append(exp_text)

    # Education
    education = cv_json.get("education", [])
    for edu in education:
        text_parts.append(str(edu))

    # Projects
    projects = cv_json.get("projects", [])
    for proj in projects:
        text_parts.append(str(proj))

    # Final embedding text
    return "\n".join(text_parts).strip()


def get_cv_embedding(text: str) -> list:
    """
    Generate CV embedding using Sentence Transformers (FREE).
    Returns a Python list of floats.
    """
    vector = embedding_model.encode(text)
    return vector.tolist()
