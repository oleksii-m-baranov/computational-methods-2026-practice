"""Додаткове завдання: три індекси на одних чанках і векторах (FAISS, Chroma cosine, Chroma за замовчуванням).

Запуск з каталогу lab5 (потрібна запущена Ollama з моделлю bge-m3):  python chroma_test.py
"""
import json

import chunking
import config
import embedder
import rag
from chroma_index import ChromaIndex

with open("rag_cases.json", encoding="utf-8") as f:
    CASES = {c["id"]: c["question"] for c in json.load(f)}

docs = chunking.load_documents(config.DOC_DIRS)
chunks = chunking.make_chunks(docs, config.CHUNK_METHOD, config.CHUNK_SIZE,
                              config.CHUNK_OVERLAP, config.WITH_TITLE)
vectors = embedder.embed([c["text"] for c in chunks])
print(f"Чанків: {len(chunks)}; MIN_SCORE = {config.MIN_SCORE}\n")

faiss_index = rag.Index(chunks, vectors)
cosine_index = ChromaIndex(chunks, vectors, "chroma_cos", "cosine")
default_index = ChromaIndex(chunks, vectors, "chroma_default", None)


def where(hit):
    return f"{hit['source']}#{hit['chunk']}"


# ---------- 1. Основна вимога: питання D1 ----------
question = CASES["D1"]
faiss_top = faiss_index.search(question, 1)[0]
cosine_top = cosine_index.search(question, 1)[0]
default_top = default_index.search(question, 1)[0]

print("ПИТАННЯ D1:", question)
print("FAISS, схожість           :", round(faiss_top["score"], 4), "->", where(faiss_top))
print("Chroma cosine, відстань   :", round(cosine_top["distance"], 4), "->", where(cosine_top))
print("Chroma за замовчуванням   :", round(default_top["distance"], 4), "->", where(default_top))

s = faiss_top["score"]
print("\nПеревірка зв'язку чисел (s = схожість FAISS):")
print(f"  1 - s      = {1 - s:.4f}   (Chroma cosine: {cosine_top['distance']:.4f})")
print(f"  2 - 2*s    = {2 - 2 * s:.4f}   (Chroma за замовчуванням: {default_top['distance']:.4f})")
print("Той самий чанк у всіх трьох:", where(faiss_top) == where(cosine_top) == where(default_top))

# ---------- 2. Що буде з порогом MIN_SCORE при «наївному» перенесенні ----------
# У tools.search_docs умова така: score >= MIN_SCORE. Якщо в неї підставити відстань, умова працює навпаки.
print("\n" + "=" * 70)
print(f"Поріг MIN_SCORE = {config.MIN_SCORE}; умова tools.py: «число >= MIN_SCORE» -> результат приймається")
print("=" * 70)
print(f"{'питання':8} {'FAISS (схожість)':>18} {'приймає?':>9} {'Chroma default (відстань)':>26} {'приймає?':>9}")
for qid in ("D1", "D2", "D3", "D4", "N1", "N2"):
    q = CASES[qid]
    f = faiss_index.search(q, 1)[0]["score"]
    d = default_index.search(q, 1)[0]["distance"]
    print(f"{qid:8} {f:18.4f} {'так' if f >= config.MIN_SCORE else 'ні':>9} "
          f"{d:26.4f} {'так' if d >= config.MIN_SCORE else 'ні':>9}")
print("\nD1-D4: відповідь у документах є, правильно приймати. N1-N2: відповіді немає, правильно відхиляти.")
