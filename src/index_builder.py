import os
import json
import faiss
import numpy as np

class VectorStore:
    def __init__(self, embedding_size=768, index_path="vector_store/faiss.index", metadata_path="vector_store/metadata.json"):
        self.embedding_size = embedding_size
        self.index_path = index_path
        self.metadata_path = metadata_path

        self.index = faiss.IndexFlatIP(embedding_size)
        
        self.metadata = []

        self._load()


    def add_item(self, embedding_vector: list, meta: dict):
        """
        Adds a single embedding + metadata entry.
        embedding_vector -> list of floats
        meta -> {"id": ..., "job_title": ..., "raw_json": ...}
        """

        if not embedding_vector:
            raise ValueError("Embedding vector is empty")

        vector_np = np.array(embedding_vector).astype("float32").reshape(1, -1)

        if vector_np.shape[1] != self.embedding_size:
            raise ValueError(f"Expected embedding size {self.embedding_size}, got {vector_np.shape[1]}")

        # Add to FAISS
        self.index.add(vector_np)

        # Add metadata for retrieval
        self.metadata.append(meta)

    def save(self):
        faiss.write_index(self.index, self.index_path)

        with open(self.metadata_path, "w", encoding="utf-8") as f:
            json.dump(self.metadata, f, indent=4, ensure_ascii=False)

        print(f"Index saved → {self.index_path}")
        print(f"Metadata saved → {self.metadata_path}")

    def _load(self):
        if os.path.exists(self.index_path):
            print(f"Loading existing FAISS index: {self.index_path}")
            self.index = faiss.read_index(self.index_path)

        if os.path.exists(self.metadata_path):
            print(f"Loading existing metadata: {self.metadata_path}")
            with open(self.metadata_path, "r", encoding="utf-8") as f:
                self.metadata = json.load(f)

    def count(self):
        return len(self.metadata)
