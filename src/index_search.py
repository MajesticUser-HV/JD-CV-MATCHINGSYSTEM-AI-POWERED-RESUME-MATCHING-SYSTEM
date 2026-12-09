import numpy as np
import json

from src.utils.weaviate_client import get_weaviate_client


class VectorSearch:
    def __init__(
        self,
        index_path="vector_store/faiss.index",
        metadata_path="vector_store/metadata.json",
        class_name="CV",
    ):
        """
        FAISS params are kept for compatibility.
        Actual search is done via Weaviate (v4).
        """
        self.index_path = index_path
        self.metadata_path = metadata_path
        self.class_name = class_name

        self.client = get_weaviate_client()
        self.dimension = 768

    def _prepare_vector(self, embedding: list):
        if not embedding:
            raise ValueError("Embedding vector is empty")

        vector_np = np.array(embedding).astype("float32")

        if vector_np.shape[0] != self.dimension:
            raise ValueError(
                f"Embedding dimension mismatch: Expected {self.dimension}, got {vector_np.shape[0]}"
            )

        return embedding

    def search(self, embedding: list, top_k: int = 5):
        """
        Returns top_k most similar items from Weaviate.
        """

        query_vector = self._prepare_vector(embedding)
        collection = self.client.collections.get(self.class_name)

        response = collection.query.near_vector(
            near_vector=query_vector,
            limit=top_k,
            return_metadata=["certainty"],
            return_properties=[
                "cv_id",
                "job_title",
                "raw_json",
                "cv_json",
                "name",
                "skills",
                "experience_years",
            ],
        )

        results = []

        if not response or not response.objects:
            return results

        for obj in response.objects:
            metadata = {}

            raw_json = obj.properties.get("raw_json")
            if raw_json:
                try:
                    metadata = json.loads(raw_json)
                except Exception:
                    metadata = {}

            metadata["name"] = obj.properties.get("name")
            metadata["skills"] = obj.properties.get("skills", [])
            metadata["job_title"] = obj.properties.get("job_title")
            metadata["cv_id"] = obj.properties.get("cv_id")
            metadata["experience_years"] = obj.properties.get("experience_years", 0)

            results.append({
                "id": obj.properties.get("cv_id"),
                "name": obj.properties.get("name"),
                "score": obj.metadata.certainty,
                "job_title": obj.properties.get("job_title"),
                "metadata": metadata,
            })

        return results

    def close(self):
        self.client.close()
