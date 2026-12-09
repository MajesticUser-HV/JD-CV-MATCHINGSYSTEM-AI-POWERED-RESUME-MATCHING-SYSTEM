import os
import json

from src.CV_pipeline.cv_parser import parse_cv
from src.CV_pipeline.cv_normalize import normalize_cv_data
from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
from src.index_builder import VectorStore
from src.index_search import VectorSearch

def test_full_cv_pipeline():

    pdf_path = r"C:\Users\vigne\Desktop\SAROJ+RESUME.pdf"
    assert os.path.exists(pdf_path)

    print("\nSTEP 1: Parsing CV")
    parsed = parse_cv(pdf_path)
    assert "name" in parsed

    print("STEP 2: Normalizing CV")
    normalized = normalize_cv_data(parsed)
    assert isinstance(normalized, dict)

    print("STEP 3: Building embedding text")
    text = build_embedding_text(normalized)
    assert len(text) > 10

    print("STEP 4: Generating embedding")
    embedding = get_cv_embedding(text)
    assert len(embedding) == 768

    store = VectorStore(
        embedding_size=768,
        index_path="vector_store/cv_faiss.index",
        metadata_path="vector_store/cv_metadata.json"
    )

    print("STEP 5: Storing CV in FAISS")
    store.add_item(
        embedding,
        meta={
            "cv_json": normalized,
            "cv_embedding": embedding,
            "name": normalized.get("name", "")
        }
    )
    store.save()

    print("STEP 6: Searching CV")
    searcher = VectorSearch(
        index_path="vector_store/cv_faiss.index",
        metadata_path="vector_store/cv_metadata.json"
    )

    results = searcher.search(embedding, top_k=3)

    assert len(results) > 0
    assert "metadata" in results[0]
    assert "cv_json" in results[0]["metadata"]

    print("\n FULL CV PIPELINE TEST PASSED ")
    
    
if __name__ == "__main__":
    test_full_cv_pipeline()
