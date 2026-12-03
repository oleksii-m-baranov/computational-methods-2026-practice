"""Порівняльний прогін ЛР4 на п'яти задачах."""

import csv
import json
import re
import time
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

import config

# Однакові умови з ЛР5.
config.MODEL = "qwen25-4k"
config.NUM_CTX = 4096
config.TEMPERATURE = 0
config.COMPRESS = "none"
config.USE_STATE = False
config.USE_CACHE = False
config.RUN_TAG = "lab4-same5"
config.LAB_LOGFILE_NAME = "run_lab4_same5"

from agent import run_agent
from langfuse import get_client, propagate_attributes


LOG = Path("logs/run_lab4_same5.log")
OUTPUT = Path("results/run_lab4_same5.csv")


def main():
    LOG.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    LOG.write_text("", encoding="utf-8")

    with open(
        "tasks.json",
        encoding="utf-8-sig",
    ) as f:
        tasks = json.load(f)

    rows = []

    print("MODEL:", config.MODEL)
    print("NUM_CTX:", config.NUM_CTX)
    print("COMPRESS:", config.COMPRESS)
    print("USE_STATE:", config.USE_STATE)
    print("USE_CACHE:", config.USE_CACHE)
    print("ALLOWED:", config.ALLOWED)

    for task in tasks:
        print(
            f"\n##### {task['id']}"
        )

        with LOG.open(
            "a",
            encoding="utf-8",
        ) as f:
            f.write(
                f"\n##### {task['id']}\n"
                f"Очікується: {task['expected']}\n"
            )

        start = time.perf_counter()

        with propagate_attributes(
            trace_name=f"lab4-same5-{task['id']}",
            tags=["lab4-same5"],
        ):
            answer = run_agent(
                task["question"],
                logfile_name="run_lab4_same5",
                task_id=task["id"],
                log_overwrite=False,
            )

        seconds = round(
            time.perf_counter() - start,
            1,
        )

        text = LOG.read_text(
            encoding="utf-8"
        ).rsplit(
            f"##### {task['id']}", 1
        )[-1]

        usage = re.findall(
            r"prompt_tokens=(\d+).*?"
            r"completion_tokens=(\d+)",
            text,
        )

        prompt_tokens = sum(
            int(p) for p, c in usage
        )

        completion_tokens = sum(
            int(c) for p, c in usage
        )

        tool_calls = len(
            re.findall(
                r"^\s*виклик\s*:",
                text,
                re.MULTILINE,
            )
        )

        searches = len(
            re.findall(
                r"^\s*виклик\s*:\s*search_books\(",
                text,
                re.MULTILINE,
            )
        )

        if "ПОМИЛКА СЕРВЕРА" in text:
            status = "server_error"
        elif "СТОП: модель не змогла" in text:
            status = "retry_limit"
        elif "СТОП: вичерпано" in text:
            status = "step_limit"
        elif "ВІДПОВІДЬ:" in text:
            status = "final"
        else:
            status = "unknown"

        rows.append({
            "id": task["id"],
            "question": task["question"],
            "expected": task["expected"],
            "answer": answer or "",
            "model": config.MODEL,
            "num_ctx": config.NUM_CTX,
            "status": status,
            "steps": len(usage),
            "tool_calls": tool_calls,
            "searches": searches,
            "prompt_tokens": prompt_tokens,
            "completion_tokens": completion_tokens,
            "total_tokens": (
                prompt_tokens + completion_tokens
            ),
            "seconds": seconds,
        })

        print("Відповідь:", answer)
        print("Статус:", status)
        print("Кроків:", len(usage))
        print("Викликів:", tool_calls)
        print("Пошуків:", searches)
        print(
            "Токенів:",
            prompt_tokens + completion_tokens,
        )
        print("Час:", seconds)

    with OUTPUT.open(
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
    print("Лог:", LOG)
    print("CSV:", OUTPUT)


if __name__ == "__main__":
    main()