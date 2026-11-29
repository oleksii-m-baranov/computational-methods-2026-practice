import argparse
import json
import time
from pathlib import Path

from langfuse import get_client, propagate_attributes

import config
from agent import run_agent


CONFIGS = {
    "none": {
        "COMPRESS": "none",
        "USE_STATE": False
    },
    "trim": {
        "COMPRESS": "trim",
        "USE_STATE": False
    },
    "trim+state": {
        "COMPRESS": "trim",
        "USE_STATE": True
    }
}


def load_task():
    with open("long_task.json", encoding="utf-8") as f:
        return json.load(f)


def normalize(text):
    return str(text).replace(" ", "").replace(",", ".")


def is_correct(answer, expected):
    if not answer:
        return False

    return normalize(expected) in normalize(answer)


def run_once(mode, repeat, series, task):

    settings = CONFIGS[mode]

    config.COMPRESS = settings["COMPRESS"]
    config.USE_STATE = settings["USE_STATE"]
    config.USE_CACHE = series.startswith("cache")

    run_id = f"{series}_{mode}_r{repeat}"

    log_path = Path("logs") / f"{run_id}.log"
    result_path = Path("results") / f"{run_id}.json"

    trace_name = f"long-{run_id}"

    langfuse = get_client()

    print("\n" + "=" * 60)
    print(f"ЗАПУСК: {run_id}")
    print(f"Модель: {config.MODEL}")
    print(f"Контекст: {config.NUM_CTX}")
    print(f"Стиснення: {config.COMPRESS}")
    print(f"Використання стану: {config.USE_STATE}")
    print(f"Кеш: {config.USE_CACHE}")
    print("=" * 60)

    started = time.perf_counter()

    with langfuse.start_as_current_observation(
        as_type="span",
        name=trace_name
    ) as root_span:

        with propagate_attributes(
            trace_name=trace_name,
            tags=["lab4", series, mode]
        ):

            root_span.update(
                input=task["question"],
                metadata={
                    "run_id": run_id,
                    "mode": mode,
                    "model": config.MODEL,
                    "num_ctx": config.NUM_CTX,
                    "compress": config.COMPRESS,
                    "use_state": config.USE_STATE,
                    "use_cache": config.USE_CACHE
                }
            )

            answer = run_agent(
                task["question"],
                max_steps=config.MAX_STEPS_LONG,
                logfile_name=str(
                    log_path.with_suffix("")
                ),
                task_id=run_id,
                log_overwrite=True
            )

            root_span.update(output=answer)

    elapsed = round(
        time.perf_counter() - started,
        2
    )

    correct = is_correct(
        answer,
        task["expected"]
    )

    result = {
        "run_id": run_id,
        "trace_name": trace_name,
        "mode": mode,
        "repeat": repeat,
        "tag": series,
        "model": config.MODEL,
        "num_ctx": config.NUM_CTX,
        "compress": config.COMPRESS,
        "use_state": config.USE_STATE,
        "use_cache": config.USE_CACHE,
        "elapsed_seconds": elapsed,
        "expected_total": float(task["expected"]),
        "answer": answer,
        "correct": correct,
        "min_calls": task["min_calls"],
        "log_path": str(log_path)
    }

    with open(
        result_path,
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            result,
            f,
            ensure_ascii=False,
            indent=2
        )

    langfuse.flush()

    print("\n" + "=" * 60)
    print(f"ЗАВЕРШЕНО: {run_id}")
    print(f"Час: {elapsed} с")
    print(f"Очікувана сума: {task['expected']} грн")
    print(f"Правильність: {correct}")
    print(f"Відповідь агента: {answer}")
    print(f"Лог: {log_path}")
    print(f"Результат: {result_path}")
    print(f"Стан: state/{run_id}.json")
    print("=" * 60)

    return result


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "mode",
        choices=[
            "none",
            "trim",
            "trim+state",
            "all"
        ]
    )

    parser.add_argument(
        "repeats",
        type=int
    )

    parser.add_argument(
        "series",
        nargs="?",
        default="main"
    )

    args = parser.parse_args()

    if args.repeats < 1:
        parser.error(
            "Кількість повторів має бути більшою за нуль"
        )

    Path("logs").mkdir(exist_ok=True)
    Path("results").mkdir(exist_ok=True)
    Path("state").mkdir(exist_ok=True)

    task = load_task()

    modes = (
        list(CONFIGS)
        if args.mode == "all"
        else [args.mode]
    )

    for mode in modes:

        for repeat in range(
            1,
            args.repeats + 1
        ):

            run_once(
                mode,
                repeat,
                args.series,
                task
            )


if __name__ == "__main__":
    main()