import numpy as np
import faiss
import json
import os

class VectorSearch:
    def __init__(self, index_path="vector_store/faiss.index", metadata_path="vector_store/metadata.json"):
        self.index_path = index_path
        self.metadata_path = metadata_path

        # Load FAISS index
        if not os.path.exists(index_path):
            raise FileNotFoundError(f"FAISS index not found at: {index_path}")

        self.index = faiss.read_index(index_path)

        # Load metadata
        if not os.path.exists(metadata_path):
            raise FileNotFoundError(f"Metadata file not found at: {metadata_path}")

        with open(metadata_path, "r", encoding="utf-8") as f:
            self.metadata = json.load(f)

        self.dimension = self.index.d

    def _prepare_vector(self, embedding: list):
        if not embedding:
            raise ValueError("Embedding vector is empty")

        vector_np = np.array(embedding).astype("float32").reshape(1, -1)

        if vector_np.shape[1] != self.dimension:
            raise ValueError(
                f"Embedding dimension mismatch: Expected {self.dimension}, got {vector_np.shape[1]}"
            )

        # Normalize for cosine similarity
        faiss.normalize_L2(vector_np)

        return vector_np

    def search(self, embedding: list, top_k: int = 5):
        """
        Returns top_k most similar items from the vector store.
        response = [
            {
                "id": ...,
                "score": ...,
                "job_title": ...,
                "metadata": ...
            }
        ]
        """

        query_vec = self._prepare_vector(embedding)

        # Perform FAISS search
        scores, indices = self.index.search(query_vec, top_k)

        # Convert to Python lists
        scores = scores[0]
        indices = indices[0]

        results = []

        for score, idx in zip(scores, indices):
            if idx < 0 or idx >= len(self.metadata):
                continue

            entry = self.metadata[idx]

            results.append({
                "id": entry.get("id"),
                "score": float(score),
                "job_title": entry.get("job_title"),
                "metadata": entry
            })

        return results
