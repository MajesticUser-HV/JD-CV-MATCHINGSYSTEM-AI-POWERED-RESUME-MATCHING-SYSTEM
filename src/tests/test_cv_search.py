import pytest
from src.index_search import VectorSearch


def test_cv_search_basic():
    """
    Basic Weaviate-backed CV search test.
    Assumes at least one CV is already inserted.
    """
    searcher = VectorSearch(class_name="CV")

    dummy_vector = [0.01] * 768
    results = searcher.search(dummy_vector, top_k=3)

    assert isinstance(results, list), "Search did not return a list"

    if not results:
        pytest.skip("No CVs found in Weaviate yet")

    first = results[0]

    assert "metadata" in first
    assert isinstance(first["metadata"], dict)

    assert "name" in first["metadata"] or "raw_json" in first["metadata"]
