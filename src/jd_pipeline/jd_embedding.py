from sentence_transformers import SentenceTransformer
from typing import Dict, List

MODEL_NAME = "all-mpnet-base-v2"
model = SentenceTransformer(MODEL_NAME)

def build_embedding_text(jd_json: Dict) -> str:
    lines = []

    title = jd_json.get("job_title")
    if title:
        lines.append(f"Job Title: {title}")

    sections = jd_json.get("sections", {})
    for sec, content in sections.items():
        lines.append(f"{sec}:")
        if isinstance(content, list):
            lines.extend(content)
        else:
            lines.append(str(content))

    for block in jd_json.get("unlabeled_sections", []):
        lines.append(block.get("text", ""))

    return "\n".join(lines)


def generate_jd_embedding(jd_json: Dict) -> List[float]:
    text = build_embedding_text(jd_json)

    if not text.strip():
        print("No text for embedding")
        return []

    embedding = model.encode(text).tolist()
    return embedding
