"""Прогін RAG-агента на п'яти задачах із tasks.json."""

import csv
import json
from pathlib import Path

import agent
import config

from langfuse import get_client, propagate_attributes
from utils.lab_logger import custom_logger


def main():
    config.DOCS_DESCRIPTION = "B"
    config.RUN_TAG = "rag-same5"
    config.LAB_LOGFILE_NAME = "run_rag"

    logger = custom_logger(
        config.LAB_LOGFILE_NAME,
        overwrite=True,
    )

    with open(
        "tasks.json",
        encoding="utf-8-sig",
    ) as f:
        tasks = json.load(f)

    rows = []

    for task in tasks:
        logger.info(
            f"\n##### {task['id']}"
        )

        logger.info(
            f"Очікується: {task['expected']}"
        )

        with propagate_attributes(
            trace_name=f"rag-same5-{task['id']}",
            tags=["rag-same5", "rag-B"],
        ):
            answer = agent.run_agent(
                task["question"],
                log_overwrite=False,
            )

        stats = agent.LAST_RUN

        rows.append({
            "id": task["id"],
            "question": task["question"],
            "expected": task["expected"],
            "answer": answer or "",
            "model": config.MODEL,
            "num_ctx": config.NUM_CTX,
            "status": stats["status"],
            "steps": stats["steps"],
            "tool_calls": len(stats["tool_calls"]),
            "searches": stats["search_docs_calls"],
            "prompt_tokens": stats["prompt_tokens"],
            "completion_tokens": stats["completion_tokens"],
            "total_tokens": stats["total_tokens"],
            "seconds": stats["seconds"],
        })

        print(
            f"{task['id']}: "
            f"steps={stats['steps']}, "
            f"tokens={stats['total_tokens']}, "
            f"seconds={stats['seconds']}"
        )

    output = Path("results/run_rag.csv")
    output.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    with output.open(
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

    get_client().flush()

    print(f"\nОброблено задач: {len(rows)}")
    print("Лог: logs/run_rag.log")
    print("CSV: results/run_rag.csv")


if __name__ == "__main__":
    main()