"""Векторний індекс на NumPy: побудова, збереження, завантаження, пошук."""

import json
import os

import numpy as np

import chunking
import config
import embedder

TRACE = []
_index = None


def settings():
    """Параметри, від яких залежить індекс."""
    return {
        "embed_model": config.EMBED_MODEL,
        "method": config.CHUNK_METHOD,
        "size": config.CHUNK_SIZE,
        "overlap": config.CHUNK_OVERLAP,
        "with_title": config.WITH_TITLE,
        "dirs": config.DOC_DIRS
    }


class NumpyIndex:
    """Індекс на NumPy з інтерфейсом, аналогічним FAISS."""

    def __init__(self, dimension):
        self.d = dimension
        self.vectors = np.empty((0, dimension), dtype="float32")

    def add(self, matrix):
        self.vectors = np.vstack((self.vectors, matrix))

    def search(self, query, k):
        if len(self.vectors) == 0:
            raise RuntimeError("Індекс не містить векторів")

        scores = query @ self.vectors.T
        order = np.argsort(-scores[0])[:k]

        result_scores = np.full((1, k), -np.inf, dtype="float32")
        result_ids = np.full((1, k), -1, dtype="int64")

        count = len(order)
        result_scores[0, :count] = scores[0, order]
        result_ids[0, :count] = order

        return result_scores, result_ids


class Index:
    def __init__(self, chunks, vectors, meta=None):
        self.chunks = chunks
        self.meta = meta or {}

        matrix = np.array(vectors, dtype="float32")
        norms = np.linalg.norm(matrix, axis=1, keepdims=True)
        matrix = matrix / np.maximum(norms, 1e-12)

        self.faiss = NumpyIndex(matrix.shape[1])
        self.faiss.add(matrix)

    @classmethod
    def build(cls, chunks):
        vectors = embedder.embed([c["text"] for c in chunks])
        return cls(chunks, vectors, settings())

    def search(self, query, k=3):
        """Повертає до k найближчих чанків."""

        q = np.array(
            embedder.embed([query]),
            dtype="float32"
        )

        norms = np.linalg.norm(q, axis=1, keepdims=True)
        q = q / np.maximum(norms, 1e-12)

        scores, ids = self.faiss.search(q, k)

        result = []

        for score, i in zip(scores[0], ids[0]):
            if i == -1:
                continue

            result.append({
                "score": float(score),
                **self.chunks[i]
            })

        return result

    def save(self, directory=None):
        directory = directory or config.INDEX_DIR
        os.makedirs(directory, exist_ok=True)

        np.save(
            os.path.join(directory, "docs.npy"),
            self.faiss.vectors
        )

        with open(
            os.path.join(directory, "chunks.json"),
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(
                self.chunks,
                f,
                ensure_ascii=False,
                indent=1
            )

        with open(
            os.path.join(directory, "meta.json"),
            "w",
            encoding="utf-8"
        ) as f:
            json.dump(
                self.meta,
                f,
                ensure_ascii=False,
                indent=1
            )

    @classmethod
    def load(cls, directory=None):
        directory = directory or config.INDEX_DIR

        with open(
            os.path.join(directory, "meta.json"),
            encoding="utf-8"
        ) as f:
            meta = json.load(f)

        if meta != settings():
            raise RuntimeError(
                "Індекс побудовано з іншими параметрами, ніж у config.py. "
                f"В індексі: {meta}. У config.py: {settings()}. "
                "Перебудуйте: python build_index.py"
            )

        obj = cls.__new__(cls)

        vectors = np.load(
            os.path.join(directory, "docs.npy")
        )

        obj.faiss = NumpyIndex(vectors.shape[1])
        obj.faiss.add(vectors)

        with open(
            os.path.join(directory, "chunks.json"),
            encoding="utf-8"
        ) as f:
            obj.chunks = json.load(f)

        obj.meta = meta

        return obj


def build_from_config():
    docs = chunking.load_documents(config.DOC_DIRS)

    chunks = chunking.make_chunks(
        docs,
        config.CHUNK_METHOD,
        config.CHUNK_SIZE,
        config.CHUNK_OVERLAP,
        config.WITH_TITLE
    )

    return Index.build(chunks)


def set_index(index):
    global _index
    _index = index


def get_index():
    global _index

    if _index is None:
        _index = Index.load()

    return _index
