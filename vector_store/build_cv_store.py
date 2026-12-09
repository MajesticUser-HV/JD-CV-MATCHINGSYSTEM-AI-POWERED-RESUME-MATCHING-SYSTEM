import os
import json
import sys

# Add project root for imports
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
sys.path.append(ROOT)

from src.CV_pipeline.cv_parser import parse_cv
from src.CV_pipeline.cv_normalize import normalize_cv_data
from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
from src.index_builder import VectorStore


def build_and_store_cv(pdf_path: str, cv_id: str):
    """
    Full CV pipeline:
    1. Parse CV PDF
    2. Normalize CV JSON
    3. Generate embedding
    4. Store in FAISS + metadata.json
    """

    print("\nSTEP 1: Parsing CV PDF")
    cv_data = parse_cv(pdf_path)
    print("Parsed CV JSON keys:", list(cv_data.keys()))

    print("\nSTEP 2: Normalizing CV")
    cv_data_norm = normalize_cv_data(cv_data)
    print("Normalized CV data ready")

    print("\nSTEP 3: Building embedding text")
    text_for_embedding = build_embedding_text(cv_data_norm)

    print("\nSTEP 4: Generating CV embedding")
    embedding = get_cv_embedding(text_for_embedding)
    print("Embedding length:", len(embedding))

    print("\nSTEP 5: Storing in FAISS vector DB")
    store = VectorStore(
        embedding_size=len(embedding),
        index_path="vector_store/cv_faiss.index",
        metadata_path="vector_store/cv_metadata.json",
    )

    store.add_item(
        embedding,
        meta={
            "id": cv_id,
            "cv_json": cv_data_norm,      
            "cv_embedding": embedding,    
            "name": cv_data_norm.get("name", ""),
            "skills": cv_data_norm.get("skills", []),
        }
    )

    store.save()

    print("\n CV successfully stored in FAISS!")
    print("Total CVs in DB:", store.count())

if __name__ == "__main__":
    SAMPLE_CV = r"C:\Users\vigne\Desktop\SAROJ+RESUME.pdf"

    build_and_store_cv(SAMPLE_CV, cv_id="cv_test_001")
