"""Перевірка контрольних запитань і обсягу RAG-корпусу."""

import collections
import json
import re
import sys

import chunking
import config


def norm(text):
    return re.sub(r"\s+", " ", text).strip()


def main():
    with open("rag_cases.json", encoding="utf-8") as f:
        cases = json.load(f)

    docs = chunking.load_documents(config.DOC_DIRS)
    whole = " ".join(norm(d["text"]) for d in docs)

    problems = []

    # Перевірка кількості запитань
    if len(cases) != 10:
        problems.append("Має бути рівно 10 запитань")

    # Перевірка унікальності ID
    ids = [c["id"] for c in cases]

    if len(ids) != len(set(ids)):
        problems.append("Повторюються ID запитань")

    # Перевірка розподілу за типами
    kinds = collections.Counter(c["kind"] for c in cases)

    for kind, need in [
        ("direct", 4),
        ("paraphrase", 4),
        ("none", 2),
    ]:
        if kinds[kind] != need:
            problems.append(
                f"Питань виду {kind}: "
                f"{kinds[kind]}, а треба {need}"
            )

    # Перевірка контрольних запитань
    for case in cases:
        case_id = case["id"]
        phrase = case["must_contain"]
        expected = case["expected"]

        if case["kind"] == "none":
            if phrase is not None or expected is not None:
                problems.append(
                    f"{case_id}: must_contain і expected "
                    "мають бути null"
                )
            continue

        if not phrase or not expected:
            problems.append(
                f"{case_id}: відсутній must_contain або expected"
            )
            continue

        # Фраза повинна містити від 3 до 6 слів
        words = len(phrase.split())

        if not 3 <= words <= 6:
            problems.append(
                f"{case_id}: must_contain містить "
                f"{words} слів, а треба від 3 до 6"
            )

        # Фраза повинна зустрічатися рівно один раз
        found = whole.count(norm(phrase))

        if found != 1:
            problems.append(
                f"{case_id}: фраза '{phrase}' "
                f"зустрічається {found} раз(ів), "
                "а треба рівно 1"
            )

        # Відповідь повинна міститися в еталонній фразі
        if expected not in phrase:
            problems.append(
                f"{case_id}: expected '{expected}' "
                "не міститься у must_contain"
            )

    # Перевірка обсягу корпусу
    total_chars = sum(len(d["text"]) for d in docs)
    tokens = total_chars / 2.5

    print(f"Документів: {len(docs)}")
    print(f"Символів: {total_chars}")
    print(f"Приблизно токенів: {tokens:.0f}")
    print(f"Вікно моделі: {config.NUM_CTX}")

    if tokens <= config.NUM_CTX:
        problems.append(
            "Документи вміщуються у вікно моделі. "
            "Необхідно збільшити обсяг корпусу."
        )

    print(f"Питань: {len(cases)} ({dict(kinds)})")

    if problems:
        print("\nПроблеми:")

        for problem in problems:
            print(" -", problem)

        sys.exit(1)

    print("\nУсе гаразд")


if __name__ == "__main__":
    main()