"""Векторний індекс FAISS: побудова, збереження та пошук."""

import json
import os

import faiss
import numpy as np

import chunking
import config
import embedder


# Записи пошукових запитів для експериментів
TRACE = []

# Поточний індекс
_index = None


def settings():
    """Повертає параметри побудови індексу."""

    return {
        "embed_model": config.EMBED_MODEL,
        "method": config.CHUNK_METHOD,
        "size": config.CHUNK_SIZE,
        "overlap": config.CHUNK_OVERLAP,
        "with_title": config.WITH_TITLE,
        "dirs": list(config.DOC_DIRS),
    }


class Index:
    """Векторний індекс документів."""

    def __init__(self, chunks, vectors, meta=None):
        self.chunks = chunks
        self.meta = meta or {}

        if not chunks:
            raise ValueError("Немає чанків для індексації")

        matrix = np.array(
            vectors,
            dtype="float32",
        )

        if matrix.ndim != 2 or len(matrix) != len(chunks):
            raise ValueError(
                "Некоректна матриця ембедингів"
            )

        # Нормалізація для косинусної схожості
        faiss.normalize_L2(matrix)

        self.faiss = faiss.IndexFlatIP(
            matrix.shape[1]
        )

        self.faiss.add(matrix)

    @classmethod
    def build(cls, chunks):
        """Будує індекс із текстових чанків."""

        vectors = embedder.embed([
            chunk["text"]
            for chunk in chunks
        ])

        return cls(
            chunks,
            vectors,
            settings(),
        )

    def search(self, query, k=3):
        """Повертає k найбільш релевантних чанків."""

        if k <= 0:
            return []

        q = np.array(
            embedder.embed([query]),
            dtype="float32",
        )

        faiss.normalize_L2(q)

        scores, ids = self.faiss.search(q, k)

        results = []

        for score, idx in zip(scores[0], ids[0]):
            # FAISS повертає -1, якщо чанків менше за k
            if idx == -1:
                continue

            results.append({
                "score": float(score),
                **self.chunks[int(idx)],
            })

        return results

    def save(self, directory=None):
        """Зберігає індекс, чанки та метадані."""

        directory = directory or config.INDEX_DIR

        os.makedirs(directory, exist_ok=True)

        faiss.write_index(
            self.faiss,
            os.path.join(directory, "docs.faiss"),
        )

        with open(
            os.path.join(directory, "chunks.json"),
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(
                self.chunks,
                f,
                ensure_ascii=False,
                indent=1,
            )

        with open(
            os.path.join(directory, "meta.json"),
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(
                self.meta,
                f,
                ensure_ascii=False,
                indent=1,
            )

    @classmethod
    def load(cls, directory=None):
        """Завантажує індекс і перевіряє сумісність."""

        directory = directory or config.INDEX_DIR

        required_files = [
            "docs.faiss",
            "chunks.json",
            "meta.json",
        ]

        for filename in required_files:
            path = os.path.join(directory, filename)

            if not os.path.isfile(path):
                raise RuntimeError(
                    f"Відсутній файл індексу: {path}. "
                    "Перебудуйте: python build_index.py"
                )

        with open(
            os.path.join(directory, "meta.json"),
            encoding="utf-8",
        ) as f:
            meta = json.load(f)

        # Перевірка сумісності параметрів
        if meta != settings():
            raise RuntimeError(
                "Індекс збудовано з іншими параметрами, "
                "ніж у config.py. "
                f"В індексі: {meta}. "
                f"У config.py: {settings()}. "
                "Перебудуйте: python build_index.py"
            )

        obj = cls.__new__(cls)

        obj.faiss = faiss.read_index(
            os.path.join(directory, "docs.faiss")
        )

        with open(
            os.path.join(directory, "chunks.json"),
            encoding="utf-8",
        ) as f:
            obj.chunks = json.load(f)

        obj.meta = meta

        if obj.faiss.ntotal != len(obj.chunks):
            raise RuntimeError(
                "Кількість векторів і чанків не збігається. "
                "Перебудуйте: python build_index.py"
            )

        return obj


def build_from_config():
    """Будує індекс за параметрами config.py."""

    docs = chunking.load_documents(
        config.DOC_DIRS
    )

    chunks = chunking.make_chunks(
        docs,
        config.CHUNK_METHOD,
        config.CHUNK_SIZE,
        config.CHUNK_OVERLAP,
        config.WITH_TITLE,
    )

    return Index.build(chunks)


def set_index(index):
    """Встановлює поточний індекс."""

    global _index
    _index = index


def get_index():
    """Завантажує індекс за необхідності."""

    global _index

    if _index is None:
        _index = Index.load()

    return _index