"""Run one baseline control trial and report tool and answer checks."""
import argparse
import json
import os
import sys
from pathlib import Path
from time import perf_counter

REPOSITORY_ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(REPOSITORY_ROOT))

from langfuse import get_client, propagate_attributes

import agent
import config


def parse_arguments(argv=None):
    parser = argparse.ArgumentParser(
        description="Run one long-task trial using the selected context-management mode."
    )
    parser.add_argument("--run-tag")
    parser.add_argument("--compress", choices=("none", "trim", "summary"))
    parser.add_argument("--use-state", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--use-cache", action=argparse.BooleanOptionalAction, default=None)
    parser.add_argument("--keep-last", type=int)
    parser.add_argument("--compress-at", type=int)
    args = parser.parse_args(argv)
    if args.keep_last is not None and args.keep_last < 1:
        parser.error("--keep-last must be at least 1")
    if args.compress_at is not None and args.compress_at < 0:
        parser.error("--compress-at cannot be negative")
    return args


def apply_overrides(args):
    if args.run_tag is not None:
        config.RUN_TAG = args.run_tag
    if args.compress is not None:
        config.COMPRESS = args.compress
    if args.use_state is not None:
        config.USE_STATE = args.use_state
    if args.use_cache is not None:
        config.USE_CACHE = args.use_cache
    if args.keep_last is not None:
        config.KEEP_LAST = args.keep_last
    if args.compress_at is not None:
        config.COMPRESS_AT = args.compress_at


def load_task():
    with open("long_task.json", encoding="utf-8") as file:
        task = json.load(file)
    if task["expected_tool_calls"] != len(task["expected_tools"]):
        raise ValueError("expected_tool_calls does not match expected_tools")
    return task


def check_answer(answer, checks):
    answer_lines = (answer or "").splitlines()
    results = []
    for check in checks:
        anchor = check.get("anchor")
        scoped_lines = (
            [line for line in answer_lines if anchor.casefold() in line.casefold()]
            if anchor
            else answer_lines
        )
        normalized_answer = "\n".join(scoped_lines).casefold()
        missing = [
            phrase
            for phrase in check["required_phrases"]
            if phrase.casefold() not in normalized_answer
        ]
        results.append({
            "id": check["id"],
            "passed": not missing,
            "missing": missing,
        })
    return results


def run_control(task):
    run_id = f"probe_{config.RUN_TAG}_r1"
    events = {}
    active_step = {"value": None}
    original_call_model = agent.call_model
    original_call_tool = agent.call_tool
    original_max_steps = config.MAX_STEPS
    original_logfile_name = config.LAB_LOGFILE_NAME
    os.makedirs("logs", exist_ok=True)

    def step_event(step):
        return events.setdefault(step, {
            "prompt_tokens": 0,
            "completion_tokens": 0,
            "model_seconds": 0.0,
            "tool_seconds": 0.0,
            "calls": [],
        })

    def measured_call_model(messages, step, logger):
        active_step["value"] = step
        event = step_event(step)
        started = perf_counter()
        try:
            response, from_cache = original_call_model(messages, step, logger)
        finally:
            event["model_seconds"] += perf_counter() - started

        if response is not None and response.usage is not None:
            event["prompt_tokens"] += response.usage.prompt_tokens or 0
            event["completion_tokens"] += response.usage.completion_tokens or 0
        return response, from_cache

    def measured_call_tool(name, arguments):
        step = active_step["value"]
        if step is None:
            raise RuntimeError("Tool call occurred before a model step was recorded")

        event = step_event(step)
        started = perf_counter()
        try:
            level, result = original_call_tool(name, arguments)
        finally:
            elapsed = perf_counter() - started
            event["tool_seconds"] += elapsed

        event["calls"].append({
            "name": name,
            "arguments": arguments,
            "level": level,
            "seconds": elapsed,
        })
        return level, result

    config.MAX_STEPS = config.MAX_STEPS_LONG
    config.LAB_LOGFILE_NAME = run_id
    agent.call_model = measured_call_model
    agent.call_tool = measured_call_tool

    started = perf_counter()
    try:
        with propagate_attributes(
            trace_name=f"long-{run_id}",
            tags=[config.RUN_TAG],
        ):
            answer = agent.run_agent(task["task"])
    finally:
        agent.call_model = original_call_model
        agent.call_tool = original_call_tool
        config.MAX_STEPS = original_max_steps
        config.LAB_LOGFILE_NAME = original_logfile_name
    wall_seconds = perf_counter() - started
    get_client().flush()

    return answer, events, wall_seconds, run_id


def print_report(answer, events, wall_seconds, task, run_id):
    print(f"\n=== Контрольний прогін: {run_id} ===")
    print(f"Модель: {config.MODEL} | NUM_CTX: {config.NUM_CTX} | RUN_TAG: {config.RUN_TAG}")
    print(
        f"COMPRESS: {config.COMPRESS} | USE_STATE: {config.USE_STATE} | "
        f"USE_CACHE: {config.USE_CACHE} | "
        f"COMPRESS_AT: {config.COMPRESS_AT} | KEEP_LAST: {config.KEEP_LAST}"
    )
    print(f"Ліміт кроків під час прогону: {config.MAX_STEPS_LONG}")
    print(f"Фактично виконано кроків моделі: {len(events)}")

    print("\n| Крок | Викликаний інструмент | prompt_tokens | completion_tokens | час, с |")
    print("|---:|---|---:|---:|---:|")
    for step in sorted(events):
        event = events[step]
        calls = event["calls"]
        if not calls:
            called = "— (відповідь без інструмента)"
        else:
            called = ", ".join(
                f"{call['name']}({call['arguments']})" for call in calls
            )
            if len(calls) > 1:
                called += f" [ПАКЕТ: {len(calls)}]"
        elapsed = event["model_seconds"] + event["tool_seconds"]
        print(
            f"| {step} | {called} | {event['prompt_tokens']} | "
            f"{event['completion_tokens']} | {elapsed:.2f} |"
        )

    prompt_total = sum(event["prompt_tokens"] for event in events.values())
    completion_total = sum(event["completion_tokens"] for event in events.values())
    model_total = sum(event["model_seconds"] for event in events.values())
    tool_total = sum(event["tool_seconds"] for event in events.values())
    actual_calls = sum(len(event["calls"]) for event in events.values())
    expected_calls = task["expected_tool_calls"]
    checks = check_answer(answer, task["checks"])
    passed_checks = sum(check["passed"] for check in checks)
    success = (
        answer is not None
        and actual_calls == expected_calls
        and passed_checks == len(checks)
    )

    print(f"\nФактическое число вызовов инструментов: {actual_calls}/{expected_calls}")
    print(f"Сумма prompt_tokens: {prompt_total}")
    print(f"Сумма completion_tokens: {completion_total}")
    print(f"Сумма времени model/tool: {model_total + tool_total:.2f} с")
    print(f"Полное время прогона: {wall_seconds:.2f} с")
    print(f"Итоговый статус: {'PASS' if success else 'FAIL'}")

    print(f"\nПроверки ответа: {passed_checks}/{len(checks)}")
    for check in checks:
        status = "PASS" if check["passed"] else "FAIL"
        missing = (
            ""
            if check["passed"]
            else f" — отсутствуют: {', '.join(check['missing'])}"
        )
        print(f"- {status} {check['id']}{missing}")

    tool_errors = [
        (step, call)
        for step, event in events.items()
        for call in event["calls"]
        if call["level"] != "ok"
    ]
    if tool_errors:
        print("\nОшибки вызовов инструментов:")
        for step, call in tool_errors:
            print(f"- шаг {step}: {call['name']} — уровень {call['level']}")

    if answer is None:
        print("\nФинальный ответ отсутствует (агент вернул None).")


def main():
    apply_overrides(parse_arguments())
    task = load_task()
    answer, events, wall_seconds, run_id = run_control(task)
    print_report(answer, events, wall_seconds, task, run_id)


if __name__ == "__main__":
    main()
