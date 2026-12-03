"""Бібліотечний агент із RAG, станом, Langfuse та статистикою."""

import sys
import time
from pathlib import Path
from copy import deepcopy

from dotenv import load_dotenv

LAB_DIR = Path(__file__).resolve().parent
load_dotenv(LAB_DIR / ".env")

# Пошук кореня репозиторію для імпорту спільного логера.
for parent in LAB_DIR.parents:
    if (parent / "utils" / "lab_logger.py").is_file():
        if str(parent) not in sys.path:
            sys.path.insert(0, str(parent))
        break

from langfuse import observe

import config
import rag

from compress import compress_messages
from dispatcher import MODEL_ERRORS, call_tool
from model import call_model
from state import AgentState
from utils.lab_logger import custom_logger


# Статистика останнього запуску.
LAST_RUN = {}


@observe(name="run_agent")
def run_agent(task, max_steps=None, log_overwrite=False):
    """Виконує запит користувача через модель та інструменти."""

    started = time.time()

    logger = custom_logger(
        config.LAB_LOGFILE_NAME,
        overwrite=log_overwrite,
    )

    if max_steps is None:
        max_steps = config.MAX_STEPS

    # Очищення статистики попереднього завдання.
    rag.TRACE.clear()

    LAST_RUN.clear()
    LAST_RUN.update({
        "task": task,
        "answer": None,
        "success": False,
        "status": None,
        "steps": 0,
        "tool_calls": [],
        "search_docs_calls": 0,
        "prompt_tokens": 0,
        "completion_tokens": 0,
        "total_tokens": 0,
        "seconds": 0.0,
        "retrieval": [],
    })

    def finish(status, answer=None):
        """Зберігає підсумок поточного запуску."""

        LAST_RUN["status"] = status
        LAST_RUN["answer"] = answer

        LAST_RUN["success"] = (
            status == "final"
            and isinstance(answer, str)
            and bool(answer.strip())
        )

        LAST_RUN["seconds"] = round(
            time.time() - started, 1
        )

        LAST_RUN["retrieval"] = deepcopy(rag.TRACE)

        logger.info(
            f"ПІДСУМОК: status={status}, "
            f"steps={LAST_RUN['steps']}, "
            f"searches={len(rag.TRACE)}, "
            f"prompt_tokens={LAST_RUN['prompt_tokens']}, "
            f"completion_tokens={LAST_RUN['completion_tokens']}, "
            f"total_tokens={LAST_RUN['total_tokens']}, "
            f"seconds={LAST_RUN['seconds']}"
        )

        return answer

    messages = [
        {"role": "system", "content": config.SYSTEM},
        {"role": "user", "content": task},
    ]

    state = AgentState() if config.USE_STATE else None

    retries = 0
    last_prompt_tokens = 0

    logger.info(f"\n{'=' * 60}")
    logger.info(f"ЗАДАЧА: {task}")
    logger.info(f"РЕЖИМ: {config.RUN_TAG}")
    logger.info(f"ОПИС SEARCH_DOCS: {config.DOCS_DESCRIPTION}")
    logger.info(f"СТИСНЕННЯ: {config.COMPRESS}")
    logger.info(f"ЗБЕРЕЖЕННЯ СТАНУ: {config.USE_STATE}")
    logger.info(f"TOP_K: {config.TOP_K}")
    logger.info(f"MIN_SCORE: {config.MIN_SCORE}")

    for step in range(1, max_steps + 1):

        old_count = len(messages)

        messages = compress_messages(
            messages,
            last_prompt_tokens,
        )

        if len(messages) < old_count:
            logger.info(
                f"TRIM: повідомлень {old_count} -> {len(messages)}"
            )

        request_messages = list(messages)

        if state is not None and state.tool_results:
            summary = state.get_summary()

            request_messages.insert(
                1,
                {
                    "role": "system",
                    "content": (
                        "Нижче наведено збережені результати викликів "
                        "інструментів. Використовуй їх як фактичні дані, "
                        "але продовжуй виконувати задачу.\n\n"
                        + summary
                    ),
                },
            )

            logger.info(
                f"STATE: збережено викликів "
                f"{state.get_tool_count()}"
            )

        response, success = call_model(request_messages)

        if not success or response is None:
            logger.error(
                f"Помилка виклику моделі на кроці {step}"
            )
            return finish("server_error")

        LAST_RUN["steps"] += 1

        msg = response.choices[0].message

        prompt_tokens = (
            response.usage.prompt_tokens
            if response.usage is not None
            else 0
        )

        completion_tokens = (
            response.usage.completion_tokens
            if response.usage is not None
            else 0
        )

        LAST_RUN["prompt_tokens"] += prompt_tokens
        LAST_RUN["completion_tokens"] += completion_tokens

        LAST_RUN["total_tokens"] += (
            prompt_tokens + completion_tokens
        )

        last_prompt_tokens = prompt_tokens

        logger.info(
            f"\n--- крок {step} | "
            f"prompt_tokens={prompt_tokens} | "
            f"completion_tokens={completion_tokens}"
        )

        if not msg.tool_calls:
            answer = msg.content

            logger.info(f"ВІДПОВІДЬ: {answer}")

            if not isinstance(answer, str) or not answer.strip():
                logger.warning("Модель повернула порожню відповідь")

            return finish("final", answer)

        messages.append(msg)

        model_failed = False

        for call in msg.tool_calls:
            name = call.function.name
            arguments = call.function.arguments

            LAST_RUN["tool_calls"].append(name)

            if name == "search_docs":
                LAST_RUN["search_docs_calls"] += 1

            logger.info(
                f"  виклик: {name}({arguments})"
            )

            trace_before = len(rag.TRACE)

            level, result = execute_tool(name, arguments)

            logger.info(f"  рівень перевірки: {level}")
            logger.info(f"  результат: {result}")

            # Запис фактичних параметрів RAG у текстовий лог.
            if name == "search_docs" and len(rag.TRACE) > trace_before:
                trace = rag.TRACE[-1]

                logger.info(
                    f"  RAG query: {trace['query']}"
                )

                logger.info(
                    f"  RAG top_score: {trace['top_score']}"
                )

                logger.info(
                    f"  RAG chunks: {len(trace['results'])}"
                )

                for item in trace["results"]:
                    logger.info(
                        f"  RAG source={item['source']} | "
                        f"chunk={item['chunk']} | "
                        f"score={item['score']:.4f}"
                    )

            result_text = str(result)

            if state is not None and level == "ok":
                state.add_tool_result(
                    name,
                    arguments,
                    result_text,
                )

            if state is not None:
                result_text = result_text[
                    :config.STATE_RESULT_CHARS
                ]

            messages.append(
                {
                    "role": "tool",
                    "tool_call_id": call.id,
                    "content": result_text,
                }
            )

            if level in MODEL_ERRORS:
                model_failed = True

        if model_failed:
            retries += 1

            logger.info(
                f"  помилок поспіль: "
                f"{retries}/{config.MAX_RETRIES}"
            )

            if retries > config.MAX_RETRIES:
                logger.info(
                    "СТОП: перевищено кількість помилок"
                )
                return finish("retry_limit")

        else:
            retries = 0

    logger.info("СТОП: вичерпано ліміт кроків")

    return finish("step_limit")


@observe(name="tool_execution")
def execute_tool(name, arguments):
    """Виконує інструмент через диспетчер перевірок."""

    return call_tool(name, arguments)


if __name__ == "__main__":
    from langfuse import get_client, propagate_attributes

    config.RUN_TAG = f"rag-{config.DOCS_DESCRIPTION}"
    config.LAB_LOGFILE_NAME = "rag_manual"

    with propagate_attributes(
        trace_name=f"{config.RUN_TAG}-manual",
        tags=[config.RUN_TAG],
    ):
        answer = run_agent(
            "Скільки друкованих книжок можна одночасно взяти додому?",
            log_overwrite=True,
        )

    print("Відповідь агента:", answer)
    print("Статистика:", LAST_RUN)

    get_client().flush()