"""Перевірка якості RAG-пошуку без агента.

python check_retrieval.py        — порівняння конфігурацій
python check_retrieval.py scores — аналіз оцінок схожості
"""

import csv
import json
import re
import sys
from pathlib import Path

import chunking
import config
import rag


CONFIGS = [
    {
        "name": "fixed-200-0",
        "method": "fixed",
        "size": 200,
        "overlap": 0,
        "title": False,
    },
    {
        "name": "fixed-500-0",
        "method": "fixed",
        "size": 500,
        "overlap": 0,
        "title": False,
    },
    {
        "name": "fixed-500-100",
        "method": "fixed",
        "size": 500,
        "overlap": 100,
        "title": False,
    },
    {
        "name": "fixed-1500-0",
        "method": "fixed",
        "size": 1500,
        "overlap": 0,
        "title": False,
    },
    {
        "name": "paragraphs-800",
        "method": "paragraphs",
        "size": 800,
        "overlap": 0,
        "title": False,
    },
    {
        "name": "paragraphs-800+title",
        "method": "paragraphs",
        "size": 800,
        "overlap": 0,
        "title": True,
    },
]

KS = [1, 3, 5]
RESULTS_DIR = Path("results")


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def contains_phrase(case, result):
    phrase = case["must_contain"]

    return (
        phrase is not None
        and norm(phrase) in norm(result["text"])
    )


def save_csv(filename, rows):
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)

    path = RESULTS_DIR / filename

    with path.open(
        "w", encoding="utf-8-sig", newline=""
    ) as f:
        writer = csv.DictWriter(
            f, fieldnames=list(rows[0].keys())
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nЗбережено: {path}")


def check_scores(cases, docs):
    chunks = chunking.make_chunks(
        docs,
        config.CHUNK_METHOD,
        config.CHUNK_SIZE,
        config.CHUNK_OVERLAP,
        config.WITH_TITLE,
    )

    index = rag.Index.build(chunks)

    print(
        f"Параметри: {config.CHUNK_METHOD}, "
        f"розмір {config.CHUNK_SIZE}, "
        f"перекриття {config.CHUNK_OVERLAP}, "
        f"заголовок {config.WITH_TITLE}\n"
    )

    good = []
    bad = []
    rows = []

    for case in cases:
        top = index.search(case["question"], 1)[0]
        has = contains_phrase(case, top)
        score = top["score"]

        if case["kind"] == "none":
            bad.append(score)
            mark = "-"
        else:
            good.append(score)
            mark = "так" if has else "НІ"

        print(
            f"{case['id']:16} "
            f"{case['kind']:11} "
            f"{score:.4f} "
            f"{mark}"
        )

        rows.append({
            "id": case["id"],
            "kind": case["kind"],
            "question": case["question"],
            "must_contain": case["must_contain"],
            "top_score": round(score, 6),
            "source": top["source"],
            "chunk": top["chunk"],
            "hit": int(has),
        })

    print(
        "\nНайнижча схожість серед питань "
        f"з відповіддю: {min(good):.4f}"
    )

    print(
        "Найвища схожість серед питань "
        f"без відповіді: {max(bad):.4f}"
    )

    if max(bad) < min(good):
        print(
            "Межі не перекриваються. "
            "MIN_SCORE можна вибрати між "
            f"{max(bad):.4f} і {min(good):.4f}"
        )
    else:
        print(
            "Межі перекриваються. "
            "Потрібно вибрати компромісний поріг."
        )

    save_csv("retrieval_scores.csv", rows)


def compare_configs(cases, docs):
    answerable = [
        c for c in cases if c["kind"] != "none"
    ]

    direct = [
        c for c in answerable
        if c["kind"] == "direct"
    ]

    paraphrase = [
        c for c in answerable
        if c["kind"] == "paraphrase"
    ]

    summary_rows = []
    detail_rows = []

    print(
        f"{'Конфігурація':22} "
        f"{'Чанків':>6} "
        f"{'Сер.довжина':>12} "
        f"{'hit@1':>7} "
        f"{'hit@3':>7} "
        f"{'hit@5':>7} "
        f"{'Прямі@3':>9} "
        f"{'Перефр.@3':>10} "
        f"{'Токени k=3':>12}"
    )

    for cfg in CONFIGS:
        chunks = chunking.make_chunks(
            docs,
            cfg["method"],
            cfg["size"],
            cfg["overlap"],
            cfg["title"],
        )

        index = rag.Index.build(chunks)

        mean_len = (
            sum(len(c["text"]) for c in chunks)
            / len(chunks)
        )

        hits = {}

        for case in cases:
            results = index.search(
                case["question"], 5
            )

            case_hits = {
                k: int(any(
                    contains_phrase(case, result)
                    for result in results[:k]
                ))
                for k in KS
            }

            hits[case["id"]] = case_hits

            detail_rows.append({
                "configuration": cfg["name"],
                "id": case["id"],
                "kind": case["kind"],
                "question": case["question"],
                "must_contain": case["must_contain"],
                "expected": case["expected"],
                "hit@1": case_hits[1],
                "hit@3": case_hits[3],
                "hit@5": case_hits[5],
                "top_score": round(
                    results[0]["score"], 6
                ),
                "top_source": results[0]["source"],
                "top_chunk": results[0]["chunk"],
                "retrieved": json.dumps(
                    results, ensure_ascii=False
                ),
            })

        def hit_rate(subset, k):
            return sum(
                hits[c["id"]][k]
                for c in subset
            ) / len(subset)

        h1 = hit_rate(answerable, 1)
        h3 = hit_rate(answerable, 3)
        h5 = hit_rate(answerable, 5)

        direct_h3 = hit_rate(direct, 3)
        paraphrase_h3 = hit_rate(paraphrase, 3)

        tokens = 3 * mean_len / 2.5

        summary_rows.append({
            "configuration": cfg["name"],
            "chunks": len(chunks),
            "mean_length": round(mean_len, 2),
            "hit@1": h1,
            "hit@3": h3,
            "hit@5": h5,
            "hit@3_direct": direct_h3,
            "hit@3_paraphrase": paraphrase_h3,
            "tokens_k3": round(tokens, 2),
        })

        print(
            f"{cfg['name']:22} "
            f"{len(chunks):6} "
            f"{mean_len:12.1f} "
            f"{h1:7.2f} "
            f"{h3:7.2f} "
            f"{h5:7.2f} "
            f"{direct_h3:9.2f} "
            f"{paraphrase_h3:10.2f} "
            f"{tokens:12.1f}",
            flush=True,
        )

    save_csv(
        "retrieval_comparison.csv",
        summary_rows,
    )

    save_csv(
        "retrieval_details.csv",
        detail_rows,
    )

    best = min(
        summary_rows,
        key=lambda row: (
            -row["hit@3"],
            row["tokens_k3"],
        ),
    )

    print(
        "\nРекомендована конфігурація: "
        f"{best['configuration']}"
    )

    print(f"hit@3: {best['hit@3']:.2f}")

    print(
        "Приблизний обсяг контексту: "
        f"{best['tokens_k3']:.1f} токенів"
    )


def main():
    with open(
        "rag_cases.json", encoding="utf-8"
    ) as f:
        cases = json.load(f)

    docs = chunking.load_documents(
        config.DOC_DIRS
    )

    if len(sys.argv) > 1 and sys.argv[1] == "scores":
        check_scores(cases, docs)
    else:
        compare_configs(cases, docs)


if __name__ == "__main__":
    main()