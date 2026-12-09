from src.CV_pipeline.cv_parser  import parse_cv
from src.CV_pipeline.cv_normalize import normalize_cv_data
from src.CV_pipeline.cv_embedding import build_embedding_text, get_cv_embedding
import json

CV_PATH = r"C:\Users\HP\OneDrive\Desktop\Resume_parser\data\cv\SAROJ+RESUME.pdf"

if __name__ == "__main__":
    parsed = parse_cv(CV_PATH)
    normalized = normalize_cv_data(parsed)

    text = build_embedding_text(normalized)
    print("----- Embedding Text Preview -----")
    print(text)

    embedding = get_cv_embedding(text)
    print("\nEmbedding length:", len(embedding))

    # Save embedding
    with open("cv_embedding_output.json", "w") as f:
        json.dump({"embedding": embedding}, f, indent=2)

    print("\nEmbedding saved to cv_embedding_output.json")
