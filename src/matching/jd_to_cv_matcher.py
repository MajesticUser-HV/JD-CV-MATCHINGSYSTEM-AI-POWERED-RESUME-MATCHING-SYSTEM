import json
from src.jd_pipeline.jd_embedding import generate_jd_embedding
from src.index_search import VectorSearch

CV_INDEX_PATH = "vector_store/cv_faiss.index"
CV_META_PATH = "vector_store/cv_metadata.json"

def match_jd_to_cvs(jd_json: dict, top_k: int = 5):
    embedding = generate_jd_embedding(jd_json)   

    searcher = VectorSearch(
        index_path="vector_store/cv_faiss.index",
        metadata_path="vector_store/cv_metadata.json"
    )

    results = searcher.search(embedding, top_k=top_k)

    formatted = []
    for r in results:
        name = r["metadata"].get("name", "Unknown")
        score = float(r["score"])  
        formatted.append({
            "name": name,
            "score": round(score, 2),
            "metadata": r["metadata"]
        })

    return formatted
