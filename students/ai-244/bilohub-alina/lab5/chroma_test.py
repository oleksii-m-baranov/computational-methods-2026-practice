"""Додаткове завдання: три індекси (FAISS, Chroma cosine, Chroma за замовчуванням) на тих самих чанках і векторах.
Запуск: python chroma_test.py"""
import chunking
import config
import embedder
import rag
from chroma_index import ChromaIndex

docs = chunking.load_documents(config.DOC_DIRS)
chunks = chunking.make_chunks(docs, config.CHUNK_METHOD, config.CHUNK_SIZE,
                              config.CHUNK_OVERLAP, config.WITH_TITLE)
vectors = embedder.embed([c["text"] for c in chunks])
import json
with open("rag_cases.json", encoding="utf-8") as f:
    question = [c for c in json.load(f) if c["id"] == "D1"][0]["question"]   # текст питання D1

faiss_top = rag.Index(chunks, vectors).search(question, 1)[0]
cosine_top = ChromaIndex(chunks, vectors, "chroma_cos", "cosine").search(question, 1)[0]
default_top = ChromaIndex(chunks, vectors, "chroma_default", None).search(question, 1)[0]

print("FAISS, схожість           :", round(faiss_top["score"], 4))
print("Chroma cosine, відстань   :", round(cosine_top["distance"], 4))
print("Chroma за замовчуванням   :", round(default_top["distance"], 4))

# додано для питання 2 завдання: чи збігаються чанки, які повернули три індекси
for name, top in [("FAISS", faiss_top), ("Chroma cosine", cosine_top), ("Chroma за замовчуванням", default_top)]:
    print(f"{name:24}: {top['source']}, чанк {top['chunk']}")
print("Один і той самий чанк у всіх трьох:",
      len({(t["source"], t["chunk"]) for t in (faiss_top, cosine_top, default_top)}) == 1)
