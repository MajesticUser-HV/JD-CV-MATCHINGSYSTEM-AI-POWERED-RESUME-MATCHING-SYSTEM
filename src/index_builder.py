import json
from src.utils.weaviate_client import get_weaviate_client
from weaviate.classes.config import Configure, Property, DataType


class VectorStore:
    def __init__(self, embedding_size=768, class_name="CV"):
        self.embedding_size = embedding_size
        self.class_name = class_name
        self.client = get_weaviate_client()
        self._ensure_schema()

    def _ensure_schema(self):
        if self.client.collections.exists(self.class_name):
            return

        self.client.collections.create(
            name=self.class_name,
            properties=[
                Property(name="cv_id", data_type=DataType.TEXT),
                Property(name="job_title", data_type=DataType.TEXT),
                Property(name="raw_json", data_type=DataType.TEXT),
                Property(name="cv_json", data_type=DataType.TEXT),
                Property(name="name", data_type=DataType.TEXT),
                Property(name="skills", data_type=DataType.TEXT_ARRAY),
                Property(name="experience_years", data_type=DataType.NUMBER),
            ],
            vectorizer_config=Configure.Vectorizer.none(),  
        )

        print(f"Created Weaviate collection: {self.class_name}")

    def add_item(self, embedding_vector: list, meta: dict):
        if not embedding_vector:
            raise ValueError("Embedding vector is empty")

        if len(embedding_vector) != self.embedding_size:
            raise ValueError(
                f"Expected embedding size {self.embedding_size}, got {len(embedding_vector)}"
            )

        collection = self.client.collections.get(self.class_name)

        properties = {
            "cv_id": meta.get("id") or meta.get("cv_id"),
            "job_title": meta.get("job_title"),
            "raw_json": json.dumps(meta.get("raw_json", {})),
            "cv_json": json.dumps(meta.get("cv_json", meta.get("raw_json", {}))),
            "name": meta.get("name"),
            "skills": meta.get("skills", []),
            "experience_years": meta.get("experience_years", 0),
        }

        collection.data.insert(
            properties=properties,
            vector=embedding_vector,
        )

    def close(self):
        self.client.close()
