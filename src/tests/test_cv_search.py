import os
import pytest
from src.index_search import VectorSearch

CV_INDEX = "vector_store/cv_faiss.index"
CV_META = "vector_store/cv_metadata.json"

def test_cv_vector_store_exists():
    assert os.path.exists(CV_INDEX), "CV FAISS index missing!"
    assert os.path.exists(CV_META), "CV metadata file missing!"

def test_cv_search_basic():
    searcher = VectorSearch(
        index_path=CV_INDEX,
        metadata_path=CV_META
    )

    dummy_vector = [0.01] * 768

    results = searcher.search(dummy_vector, top_k=3)

    assert isinstance(results, list)
    assert len(results) > 0, "Search returned zero CVs"

    # check metadata
    first = results[0]
    assert "metadata" in first
    assert "cv_json" in first["metadata"]
    assert "cv_embedding" in first["metadata"]
