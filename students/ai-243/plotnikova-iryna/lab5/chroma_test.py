"""Додаткове завдання: порівняння індексу на numpy (заміна FAISS) та Chroma."""
import json

import chunking
import config
import embedder
import rag
from chroma_index import ChromaIndex

docs = chunking.load_documents(config.DOC_DIRS)
chunks = chunking.make_chunks(docs, config.CHUNK_METHOD, config.CHUNK_SIZE,
                              config.CHUNK_OVERLAP, config.WITH_TITLE)
vectors = embedder.embed([c["text"] for c in chunks])
with open("rag_cases.json", encoding="utf-8") as f:
    question = next(c["question"] for c in json.load(f) if c["id"] == "D1")

faiss_top = rag.Index(chunks, vectors).search(question, 1)[0]
cosine_top = ChromaIndex(chunks, vectors, "chroma_cos", "cosine").search(question, 1)[0]
default_top = ChromaIndex(chunks, vectors, "chroma_default", None).search(question, 1)[0]

print("FAISS/numpy, схожість     :", round(faiss_top["score"], 4), "|", faiss_top["source"], faiss_top["chunk"])
print("Chroma cosine, відстань   :", round(cosine_top["distance"], 4), "|", cosine_top["source"], cosine_top["chunk"])
print("Chroma за замовчуванням   :", round(default_top["distance"], 4), "|", default_top["source"], default_top["chunk"])
print("1 - cosine_dist           :", round(1 - cosine_top["distance"], 4))
print("2 - 2*sim (L2^2)          :", round(2 - 2 * faiss_top["score"], 4))
