
"""Аналіз результатів 90 експериментів RAG."""

import csv
import json
import statistics
from collections import Counter
from pathlib import Path

from evaluate_answers import evaluate


RESULTS = Path("results")
INPUT = RESULTS / "rag_backup.csv"

CONFIGS = ["A", "B", "C"]

CATEGORIES = [
    "ok",
    "no_search",
    "miss",
    "ignored",
    "refused",
    "invented",
]


def save_csv(path, rows):
    with path.open(
        "w",
        encoding="utf-8-sig",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=list(rows[0].keys()),
        )

        writer.writeheader()
        writer.writerows(rows)


def med(rows, field):
    return statistics.median(
        float(row[field]) for row in rows
    )


def main():
    with INPUT.open(
        encoding="utf-8-sig",
        newline="",
    ) as f:
        rows = list(csv.DictReader(f))

    with open(
        "rag_cases.json",
        encoding="utf-8-sig",
    ) as f:
        cases = {
            case["id"]: case
            for case in json.load(f)
        }

    expected_keys = {
        (name, repeat, case_id)
        for name in CONFIGS
        for repeat in range(1, 4)
        for case_id in cases
    }

    actual_keys = {
        (
            row["config"],
            int(row["repeat"]),
            row["id"],
        )
        for row in rows
    }

    if len(rows) != 90 or actual_keys != expected_keys:
        raise RuntimeError(
            "Неповний експеримент або дублікати."
        )

    print("Перевірено: 90 унікальних запусків.")

    changed = 0

    # Автоматичне оцінювання.
    for row in rows:
        case = cases[row["id"]]
        trace = json.loads(row["retrieval"])

        verdict = evaluate(
            case,
            row["answer"],
            trace,
        )

        old = (
            row["correct"],
            row["category"],
        )

        new = (
            str(verdict["correct"]),
            verdict["category"],
        )

        if old != new:
            changed += 1

            print(
                f"Переоцінка: "
                f"{row['config']}-r{row['repeat']}-"
                f"{row['id']}: "
                f"{old} -> {new}"
            )

        row["correct"] = new[0]
        row["category"] = new[1]
        row["hit"] = str(verdict["hit"])

    print(f"Автоматично переоцінено: {changed}")

    # Застосування результатів ручної перевірки.
    with open(
        "manual_reviews.json",
        encoding="utf-8-sig",
    ) as f:
        reviews = json.load(f)

    manual_count = 0
    reviewed_keys = set()

    for review in reviews:
        for repeat in review["repeats"]:
            key = (
                review["config"],
                repeat,
                review["id"],
            )

            if key in reviewed_keys:
                raise RuntimeError(
                    "Дубль ручної оцінки."
                )

            matches = [
                row for row in rows
                if row["config"] == review["config"]
                and row["id"] == review["id"]
                and int(row["repeat"]) == repeat
            ]

            if len(matches) != 1:
                raise RuntimeError(
                    "Не знайдено унікальний запис."
                )

            row = matches[0]

            if row["kind"] != "none":
                raise RuntimeError(
                    "Некоректний тип питання."
                )

            if not row["answer"].strip():
                raise RuntimeError(
                    "Порожню відповідь не можна "
                    "зарахувати як відмову."
                )

            if (
                review["correct"] != 1
                or review["category"] != "refused"
            ):
                raise RuntimeError(
                    "Некоректна ручна оцінка."
                )

            row["correct"] = str(review["correct"])
            row["category"] = review["category"]

            reviewed_keys.add(key)
            manual_count += 1

            print(
                f"Ручна оцінка: "
                f"{row['config']}-r{repeat}-"
                f"{row['id']}: "
                f"{row['category']}"
            )

            print(
                f"Причина: {review['reason']}"
            )

    print(f"Ручних оцінок: {manual_count}")

    # Збереження остаточних оцінок.
    save_csv(
        RESULTS / "rag_reviewed.csv",
        rows,
    )

    save_csv(
        RESULTS / "rag.csv",
        rows,
    )

    # Формування підсумкової статистики.
    summary = []

    for name in CONFIGS:
        part = [
            row for row in rows
            if row["config"] == name
        ]

        answerable = [
            row for row in part
            if row["kind"] != "none"
        ]

        none_cases = [
            row for row in part
            if row["kind"] == "none"
        ]

        summary.append({
            "config": name,
            "runs": len(part),
            "answerable": len(answerable),
            "correct": sum(
                int(r["correct"])
                for r in answerable
            ),
            "searched": sum(
                int(r["searches"]) > 0
                for r in answerable
            ),
            "hit": sum(
                int(r["hit"])
                for r in answerable
            ),
            "none_correct": sum(
                int(r["correct"])
                for r in none_cases
            ),
            "median_steps": med(
                part, "steps"
            ),
            "median_prompt_tokens": med(
                part, "prompt_tokens"
            ),
            "median_completion_tokens": med(
                part, "completion_tokens"
            ),
            "median_total_tokens": med(
                part, "total_tokens"
            ),
            "median_seconds": med(
                part, "seconds"
            ),
            "total_seconds": round(
                sum(float(r["seconds"]) for r in part),
                1,
            ),
            "search_docs_calls": sum(
                int(r["search_docs_calls"])
                for r in part
            ),
            "empty_answers": sum(
                not r["answer"].strip()
                for r in part
            ),
        })

    print("\nТАБЛИЦЯ 5. ПІДСУМОК ЗА ОПИСАМИ")

    print(
        f"{'Опис':5}"
        f"{'Правильно':>12}"
        f"{'Шукав':>10}"
        f"{'Кроків':>10}"
        f"{'Токенів входу':>16}"
        f"{'Час, с':>10}"
    )

    for row in summary:
        print(
            f"{row['config']:5}"
            f"{row['correct']:>8}/24"
            f"{row['searched']:>7}/24"
            f"{row['median_steps']:10.1f}"
            f"{row['median_prompt_tokens']:16.0f}"
            f"{row['median_seconds']:10.1f}"
        )

    failures = []

    print("\nТАБЛИЦЯ 6. КАТЕГОРІЇ РЕЗУЛЬТАТІВ")

    print(
        f"{'Категорія':20}"
        f"{'A':>8}"
        f"{'B':>8}"
        f"{'C':>8}"
    )

    for category in CATEGORIES:
        item = {"category": category}

        for name in CONFIGS:
            item[name] = sum(
                row["config"] == name
                and row["category"] == category
                for row in rows
            )

        failures.append(item)

        print(
            f"{category:20}"
            f"{item['A']:8}"
            f"{item['B']:8}"
            f"{item['C']:8}"
        )

    print("\nДОДАТКОВА СТАТИСТИКА")

    for row in summary:
        print(
            f"{row['config']}: "
            f"порожніх відповідей="
            f"{row['empty_answers']} | "
            f"викликів search_docs="
            f"{row['search_docs_calls']} | "
            f"правильних відмов="
            f"{row['none_correct']}/6 | "
            f"загальний час="
            f"{row['total_seconds']:.1f} с"
        )

    print("\nСТАТУСИ ЗАПУСКІВ")

    for status, count in Counter(
        row["status"] for row in rows
    ).items():
        print(f"{status}: {count}")

    print("\nПОШУКОВІ ЗАПИТИ")

    for row in rows:
        for search in json.loads(row["retrieval"]):
            print(
                f"\n{row['config']}-r{row['repeat']}-"
                f"{row['id']}"
            )

            print("Питання:", row["question"])
            print("Query:", search["query"])
            print("Top score:", search["top_score"])
            print("Чанків:", len(search["results"]))

    save_csv(
        RESULTS / "rag_summary.csv",
        summary,
    )

    save_csv(
        RESULTS / "rag_categories.csv",
        failures,
    )

    print("\nЗБЕРЕЖЕНО:")
    print("results/rag.csv")
    print("results/rag_reviewed.csv")
    print("results/rag_summary.csv")
    print("results/rag_categories.csv")

    print("\nПочаткові дані: results/rag_backup.csv")
    print("Остаточні дані: results/rag.csv")
    print("Ручне оцінювання завершено.")


if __name__ == "__main__":
    main()
