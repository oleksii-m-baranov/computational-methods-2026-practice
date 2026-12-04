"""Додаткове завдання: той самий індекс на Chroma."""
import chromadb
import numpy as np
from chromadb.errors import NotFoundError

import embedder


class ChromaIndex:
    def __init__(self, chunks, vectors, path="chroma_db", space="cosine"):
        client = chromadb.PersistentClient(path=path)
        try:
            client.delete_collection("docs")
        except NotFoundError:
            pass
        settings = {"configuration": {"hnsw": {"space": space}}} if space else {}
        self.collection = client.create_collection("docs", **settings)
        matrix = np.array(vectors, dtype="float32")
        matrix = matrix / np.linalg.norm(matrix, axis=1, keepdims=True)
        self.collection.add(
            ids=[f"c{i}" for i in range(len(chunks))],
            documents=[chunk["text"] for chunk in chunks],
            embeddings=matrix.tolist(),
            metadatas=[
                {"source": chunk["source"], "chunk": chunk["chunk"]}
                for chunk in chunks
            ],
        )

    def search(self, query, k=3):
        query_vector = np.array(embedder.embed([query])[0], dtype="float32")
        query_vector = query_vector / np.linalg.norm(query_vector)
        result = self.collection.query(
            query_embeddings=[query_vector.tolist()],
            n_results=k,
        )
        return [
            {
                "distance": float(distance),
                "source": metadata["source"],
                "chunk": metadata["chunk"],
                "text": text,
            }
            for text, metadata, distance in zip(
                result["documents"][0],
                result["metadatas"][0],
                result["distances"][0],
            )
        ]
