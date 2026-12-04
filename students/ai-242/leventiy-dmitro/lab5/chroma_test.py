"""Додаткове завдання: порівняння FAISS і Chroma (cosine та за замовчуванням) на питанні D1."""
import json
import shutil

import chunking
import config
import embedder
import rag
from chroma_index import ChromaIndex

docs = chunking.load_documents(config.DOC_DIRS)
chunks = chunking.make_chunks(docs, config.CHUNK_METHOD, config.CHUNK_SIZE,
                              config.CHUNK_OVERLAP, config.WITH_TITLE)
vectors = embedder.embed([c["text"] for c in chunks])

# текст питання D1 беремо з rag_cases.json, щоб не вставляти вручну
with open("rag_cases.json", encoding="utf-8") as f:
    cases = {c["id"]: c for c in json.load(f)}
question = cases["D1"]["question"]

faiss_top = rag.Index(chunks, vectors).search(question, 1)[0]
cosine_top = ChromaIndex(chunks, vectors, "chroma_cos", "cosine").search(question, 1)[0]
default_top = ChromaIndex(chunks, vectors, "chroma_default", None).search(question, 1)[0]

print("Питання D1                :", question)
print("FAISS, схожість           :", round(faiss_top["score"], 4))
print("Chroma cosine, відстань   :", round(cosine_top["distance"], 4))
print("Chroma за замовчуванням   :", round(default_top["distance"], 4))

same = (faiss_top["source"] == cosine_top["source"] == default_top["source"]
        and faiss_top["chunk"] == cosine_top["chunk"] == default_top["chunk"])
print("Чанки збігаються?         :", same, f"({faiss_top['source']}, чанк {faiss_top['chunk']})")
print("MIN_SCORE у config.py     :", config.MIN_SCORE)

# перевірка зв'язку чисел: 1 - s (cosine) і 2 - 2s (квадрат евклідової відстані)
s = faiss_top["score"]
print("1 - s                     :", round(1 - s, 4))
print("2 - 2s                    :", round(2 - 2 * s, 4))

# тимчасові бази Chroma не потрібні в репозиторії
shutil.rmtree("chroma_cos", ignore_errors=True)
shutil.rmtree("chroma_default", ignore_errors=True)