"""Перевірка фільтрації RAG за MIN_SCORE."""

import json
import config
import rag
import tools


def main():
    with open("rag_cases.json", encoding="utf-8") as f:
        cases = json.load(f)

    print("MIN_SCORE:", config.MIN_SCORE)

    correct = 0

    for case in cases:
        tools.search_docs(case["question"])

        trace = rag.TRACE[-1]
        phrase = case["must_contain"]
        results = trace["results"]

        hit = bool(
            phrase and any(
                phrase in r["text"]
                for r in results
            )
        )

        assert all(
            r["score"] >= config.MIN_SCORE
            for r in results
        )

        if case["kind"] == "none":
            passed = not results
        else:
            passed = hit

        correct += int(passed)

        print(
            f"{case['id']:16} "
            f"top_score={trace['top_score']:.4f} "
            f"chunks={len(results)} "
            f"hit={hit} "
            f"{'OK' if passed else 'FAIL'}"
        )

    print(f"\nУспішних перевірок: {correct}/{len(cases)}")


if __name__ == "__main__":
    main()