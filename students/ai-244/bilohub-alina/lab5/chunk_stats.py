"""Допоміжний скрипт до кроку 3: числа для табл. 1 (документ d01) і факти, розрізані між чанками.
Запуск: python chunk_stats.py"""
import json
import re

import chunking


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


docs = chunking.load_documents(["data/docs"])
d01 = [d for d in docs if d["source"] == "d01.txt"]
with open("rag_cases.json", encoding="utf-8") as f:
    cases = [c for c in json.load(f) if c["must_contain"]]

MODES = [("fixed", 200, 0), ("fixed", 500, 100), ("paragraphs", 800, 0)]
print("Таблиця 1 (документ d01.txt):")
print(f"{'спосіб':26} {'чанків':>7} {'посеред речення':>16} {'найбільший':>11}")
for method, size, overlap in MODES:
    texts = [c["text"] for c in chunking.make_chunks(d01, method, size, overlap)]
    cut = sum(1 for t in texts if not t.rstrip().endswith((".", "!", "?", "…", ":")))
    print(f"{method + ', ' + str(size) + ', перекриття ' + str(overlap):26} {len(texts):7} {cut:16} {max(len(t) for t in texts):11}")

def sentence_with(doc_text, phrase):
    """Речення документа, у якому міститься фраза."""
    for s in re.split(r"(?<=[.!?])\s+", doc_text.replace("\n", " ")):
        if norm(phrase) in norm(s):
            return norm(s)
    return None


def split_cases(docs, chunks):
    """Питання, для яких речення з відповіддю не лежить повністю в одному чанку."""
    out = []
    for case in cases:
        for doc in docs:
            sentence = sentence_with(doc["text"], case["must_contain"])
            if sentence and not any(sentence in norm(c["text"]) for c in chunks if c["source"] == doc["source"]):
                out.append(case["id"])
    return out


print("\nПитання, у яких речення з відповіддю розрізано між чанками (усі п'ять документів):")
for method, size, overlap in MODES + [("fixed", 500, 0), ("fixed", 1500, 0)]:
    chunks = chunking.make_chunks(docs, method, size, overlap)
    split = split_cases(docs, chunks)
    print(f"  {method}, {size}, перекриття {overlap}: {len(split)} з {len(cases)} {split}")

print("\nПриклад розрізаного факту (fixed, 200, 0):")
shown = False
chunks_all = chunking.make_chunks(docs, "fixed", 200, 0)
for case in cases:
    for doc in docs:
        sentence = sentence_with(doc["text"], case["must_contain"])
        if not sentence:
            continue
        chunks = [c for c in chunks_all if c["source"] == doc["source"]]
        if any(sentence in norm(c["text"]) for c in chunks):
            continue
        # перший чанк, що містить початок фрази, і наступний
        for i, c in enumerate(chunks):
            if norm(case["must_contain"].split()[0]) in norm(c["text"]) or i == len(chunks) - 1:
                pass
        pos = doc["text"].find(case["must_contain"])
        k = max(pos // 200, 0)
        print(f"Питання {case['id']}, речення з відповіддю: «{sentence}»")
        for j in (k, k + 1):
            if j < len(chunks):
                print(f"--- чанк {j + 1} з файла {doc['source']}: {chunks[j]['text']!r}")
        shown = True
        break
    if shown:
        break
if not shown:
    print("  (у цій конфігурації жодне речення з відповіддю не розрізано, візьміть приклад з іншої)")
