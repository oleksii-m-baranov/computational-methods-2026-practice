import time

from langfuse import observe

import config
from model import call_model
from dispatcher import call_tool, check_response, MODEL_ERRORS
from compress import compress_history
from state import TaskState
from utils.lab_logger import custom_logger


# Статистика останнього прогону для measure_rag.py
LAST_RUN = {}


@observe()
def run_agent(
    task,
    max_steps=None,
    logfile_name=None,
    task_id="task",
    log_overwrite=False
):
    max_steps = max_steps or config.MAX_STEPS
    logfile_name = logfile_name or config.LAB_LOGFILE_NAME

    logger = custom_logger(
        logfile_name,
        overwrite=log_overwrite
    )

    messages = [
        {
            "role": "system",
            "content": config.SYSTEM
        },
        {
            "role": "user",
            "content": task
        }
    ]

    retries = 0

    state = TaskState(task_id)
    state.save()

    started = time.perf_counter()

    steps = 0
    prompt_total = 0
    completion_total = 0

    def finish(status, answer=None):
        LAST_RUN.clear()

        LAST_RUN.update({
            "status": status,
            "steps": steps,
            "prompt_tokens": prompt_total,
            "completion_tokens": completion_total,
            "seconds": round(
                time.perf_counter() - started, 2
            )
        })

        return answer

    logger.info(f"\n{'=' * 60}")
    logger.info(f"ЗАДАЧА: {task}")

    for step in range(1, max_steps + 1):

        response, from_cache = call_model(
            messages,
            step,
            logger
        )

        if response is None or not response.choices:
            logger.info("СТОП: модель не відповідає")
            return finish("server_error")

        msg = response.choices[0].message

        used = (
            response.usage.prompt_tokens
            if response.usage else 0
        )

        completion = (
            response.usage.completion_tokens
            if response.usage else 0
        )

        steps += 1
        prompt_total += used
        completion_total += completion

        logger.info(
            f"\n--- крок {step}"
            f" | помилок поспіль={retries}"
            f" | prompt_tokens={used}"
            f" | completion_tokens={completion}"
            + (" | з кешу" if from_cache else "")
        )

        level, text = check_response(response)

        if level != "ok":
            logger.info(f"  рівень   : {level}")
            logger.info(f"  текст    : {msg.content}")

            retries += 1

            if retries > config.MAX_RETRIES:
                logger.info(
                    "СТОП: модель не змогла "
                    "сформувати правильний виклик"
                )
                return finish("retry_limit")

            if text is not None:
                messages.append({
                    "role": "assistant",
                    "content": msg.content or ""
                })

                messages.append({
                    "role": "user",
                    "content": text
                })

            continue

        if not msg.tool_calls:

            if not msg.content or not msg.content.strip():
                retries += 1

                if retries > config.MAX_RETRIES:
                    logger.info(
                        "СТОП: модель повертає порожні відповіді"
                    )
                    return finish("retry_limit")

                messages.append({
                    "role": "user",
                    "content": (
                        "Повтори спробу. Використай необхідний "
                        "інструмент або дай змістовну відповідь."
                    )
                })

                continue

            logger.info(f"ВІДПОВІДЬ: {msg.content}")

            return finish("final", msg.content)

        messages.append(
            msg.model_dump(exclude_none=True)
        )

        model_failed = False

        for call in msg.tool_calls:

            name = call.function.name
            arguments = call.function.arguments

            logger.info(
                f"  виклик   : {name}({arguments})"
            )

            level, result = call_tool(
                name,
                arguments
            )

            logger.info(f"  рівень   : {level}")
            logger.info(f"  результат: {result}")

            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": str(result)
            })

            if level == "ok":
                state.record(
                    name,
                    arguments,
                    result
                )

            if level in MODEL_ERRORS:
                model_failed = True

        if model_failed:
            retries += 1

            if retries > config.MAX_RETRIES:
                logger.info(
                    "СТОП: модель не змогла "
                    "сформувати правильний виклик"
                )

                return finish("retry_limit")

        else:
            retries = 0

        messages = compress_history(
            messages,
            task,
            used,
            state,
            logger
        )

    logger.info("СТОП: вичерпано ліміт кроків")

    return finish("step_limit")


if __name__ == "__main__":
    result = run_agent(
        "Потрібен ноутбук для навчання"
    )

    print("Відповідь агента:", result)