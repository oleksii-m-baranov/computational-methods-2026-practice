import json
import os

import numpy as np

import chunking
import config
import embedder
import rag
from chroma_index import ChromaIndex


with open("rag_cases.json", encoding="utf-8") as file:
    question = next(
        case["question"]
        for case in json.load(file)
        if case["id"] == "D1"
    )

docs = chunking.load_documents(config.DOC_DIRS)
chunks = chunking.make_chunks(
    docs,
    config.CHUNK_METHOD,
    config.CHUNK_SIZE,
    config.CHUNK_OVERLAP,
    config.WITH_TITLE,
)
faiss_index = rag.Index.load()
if chunks != faiss_index.chunks:
    raise RuntimeError("Нарізання з config.py не збігається з основним індексом")

vectors = np.vstack(
    [faiss_index.faiss.reconstruct(i) for i in range(faiss_index.faiss.ntotal)]
)
if len(chunks) != len(vectors):
    raise RuntimeError("Кількість чанків не збігається з кількістю векторів")

os.makedirs("chroma_db", exist_ok=True)
embedder.CACHE_PATH = os.path.join("chroma_db", "query_embeddings_cache.json")

faiss_top = faiss_index.search(question, 1)[0]
cosine_top = ChromaIndex(
    chunks, vectors, "chroma_db/chroma_cos", "cosine"
).search(question, 1)[0]
default_top = ChromaIndex(
    chunks, vectors, "chroma_db/chroma_default", None
).search(question, 1)[0]

print("documents:", len(docs))
print("chunks:", len(chunks))
print("vector_shape:", vectors.shape)
print("question:", question)
print("FAISS, схожість           :", round(faiss_top["score"], 4))
print("Chroma cosine, відстань   :", round(cosine_top["distance"], 4))
print("Chroma за замовчуванням   :", round(default_top["distance"], 4))

for label, result in (
    ("FAISS", faiss_top),
    ("Chroma cosine", cosine_top),
    ("Chroma default", default_top),
):
    print(f"{label} top1: {result['source']} chunk={result['chunk']}")
    print(f"{label} text:")
    print(result["text"])

faiss_chunk = (faiss_top["source"], faiss_top["chunk"])
cosine_chunk = (cosine_top["source"], cosine_top["chunk"])
default_chunk = (default_top["source"], default_top["chunk"])
print("FAISS and Chroma cosine top1 match:", faiss_chunk == cosine_chunk)
print("FAISS and Chroma default top1 match:", faiss_chunk == default_chunk)
