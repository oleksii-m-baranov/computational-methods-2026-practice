"""Вимірювання RAG-агента для описів A/B/C.

Запуск:
    python measure_rag.py B 1
    python measure_rag.py
    python measure_rag.py --resume
"""

import argparse
import csv
import json
import statistics
from pathlib import Path

import agent
import config

from evaluate_answers import evaluate
from langfuse import get_client, propagate_attributes
from utils.lab_logger import custom_logger


CONFIGS = ["A", "B", "C"]

OUTPUT = Path("results/rag.csv")

FIELDS = [
    "config",
    "repeat",
    "id",
    "kind",
    "question",
    "must_contain",
    "expected",
    "searches",
    "hit",
    "correct",
    "category",
    "top_score",
    "answer",
    "status",
    "steps",
    "prompt_tokens",
    "completion_tokens",
    "total_tokens",
    "seconds",
    "search_docs_calls",
    "queries",
    "retrieval",
]


def load_cases():
    with open(
        "rag_cases.json",
        encoding="utf-8-sig",
    ) as f:
        return json.load(f)


def load_rows():
    if not OUTPUT.exists():
        return []

    with OUTPUT.open(
        encoding="utf-8-sig",
        newline="",
    ) as f:
        reader = csv.DictReader(f)

        if reader.fieldnames != FIELDS:
            return []

        return list(reader)


def save_rows(rows):
    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    temporary = OUTPUT.with_suffix(".tmp")

    with temporary.open(
        "w",
        encoding="utf-8",
        newline="",
    ) as f:
        writer = csv.DictWriter(
            f,
            fieldnames=FIELDS,
        )

        writer.writeheader()
        writer.writerows(rows)

    temporary.replace(OUTPUT)


def row_key(row):
    return (
        row["config"],
        int(row["repeat"]),
        row["id"],
    )


def run_case(name, repeat, case, log_name):
    run_id = f"{name}-r{repeat}-{case['id']}"

    config.DOCS_DESCRIPTION = name
    config.RUN_TAG = f"rag-{name}"
    config.LAB_LOGFILE_NAME = log_name

    logger = custom_logger(
        log_name,
        overwrite=False,
    )

    logger.info(f"\n##### {run_id}")

    with propagate_attributes(
        trace_name=f"rag-{run_id}",
        tags=[f"rag-{name}"],
    ):
        answer = agent.run_agent(
            case["question"],
            log_overwrite=False,
        )

    stats = agent.LAST_RUN
    trace = stats["retrieval"]

    verdict = evaluate(
        case,
        answer,
        trace,
    )

    top_score = (
        trace[0]["top_score"]
        if trace else None
    )

    return {
        "config": name,
        "repeat": repeat,
        "id": case["id"],
        "kind": case["kind"],
        "question": case["question"],
        "must_contain": case["must_contain"],
        "expected": case["expected"],
        "searches": verdict["searches"],
        "hit": verdict["hit"],
        "correct": verdict["correct"],
        "category": verdict["category"],
        "top_score": (
            round(top_score, 4)
            if top_score is not None
            else ""
        ),
        "answer": answer or "",
        "status": stats["status"],
        "steps": stats["steps"],
        "prompt_tokens": stats["prompt_tokens"],
        "completion_tokens": stats["completion_tokens"],
        "total_tokens": stats["total_tokens"],
        "seconds": stats["seconds"],
        "search_docs_calls": stats["search_docs_calls"],
        "queries": json.dumps(
            [item["query"] for item in trace],
            ensure_ascii=False,
        ),
        "retrieval": json.dumps(
            trace,
            ensure_ascii=False,
        ),
    }


def print_summary(rows, names):
    print("\n=== ПІДСУМОК ===")

    for name in names:
        part = [
            row for row in rows
            if row["config"] == name
        ]

        if not part:
            continue

        answerable = [
            row for row in part
            if row["kind"] != "none"
        ]

        correct = sum(
            int(row["correct"])
            for row in answerable
        )

        searched = sum(
            int(row["searches"]) > 0
            for row in answerable
        )

        median_steps = statistics.median(
            int(row["steps"])
            for row in part
        )

        print(
            f"{name}: "
            f"правильно {correct}/{len(answerable)} | "
            f"шукав {searched}/{len(answerable)} | "
            f"кроків, медіана: {median_steps}"
        )

    print(f"\nРядків у CSV: {len(rows)}")
    print(f"Результати: {OUTPUT}")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "variant",
        nargs="?",
        choices=CONFIGS,
    )

    parser.add_argument(
        "repeats",
        nargs="?",
        type=int,
        default=3,
    )

    parser.add_argument(
        "--resume",
        action="store_true",
    )

    args = parser.parse_args()

    if args.repeats < 1:
        parser.error("Кількість повторів має бути >= 1")

    names = (
        [args.variant]
        if args.variant
        else CONFIGS
    )

    cases = load_cases()
    rows = load_rows()

    if not args.resume:
        rows = [
            row for row in rows
            if row["config"] not in names
        ]

        save_rows(rows)

    completed = {
        row_key(row)
        for row in rows
    }

    total = (
        len(names)
        * args.repeats
        * len(cases)
    )

    progress = 0

    print(f"Модель: {config.MODEL}")
    print(f"NUM_CTX: {config.NUM_CTX}")
    print(f"TOP_K: {config.TOP_K}")
    print(f"MIN_SCORE: {config.MIN_SCORE}")
    print(f"Заплановано запусків: {total}")

    try:
        for repeat in range(1, args.repeats + 1):
            for name in names:

                log_name = f"rag_{name}-r{repeat}"

                custom_logger(
                    log_name,
                    overwrite=not args.resume,
                )

                for case in cases:
                    key = (
                        name,
                        repeat,
                        case["id"],
                    )

                    progress += 1

                    if key in completed:
                        print(
                            f"[{progress}/{total}] "
                            f"{key}: вже виконано",
                            flush=True,
                        )
                        continue

                    print(
                        f"\n[{progress}/{total}] "
                        f"{name}-r{repeat}-{case['id']}",
                        flush=True,
                    )

                    row = run_case(
                        name,
                        repeat,
                        case,
                        log_name,
                    )

                    rows.append(row)
                    completed.add(key)

                    save_rows(rows)

                    print(
                        f"Категорія: {row['category']} | "
                        f"correct={row['correct']} | "
                        f"hit={row['hit']} | "
                        f"час={row['seconds']} с",
                        flush=True,
                    )

    except KeyboardInterrupt:
        print(
            "\nЕксперимент перервано. "
            "Завершені результати збережено."
        )

    finally:
        get_client().flush()

    print_summary(rows, names)


if __name__ == "__main__":
    main()