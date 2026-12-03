from langfuse import observe

import config
from model import call_model
from dispatcher import call_tool, check_response, MODEL_ERRORS
from compress import compress_history
from state import TaskState
from utils.lab_logger import custom_logger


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

    logger.info(f"\n{'=' * 60}")
    logger.info(f"ЗАДАЧА: {task}")

    for step in range(1, max_steps + 1):

        response, from_cache = call_model(
            messages,
            step,
            logger
        )

        if response is None:
            return None

        if not response.choices:
            logger.info("СТОП: модель не повернула відповіді")
            return None

        choice = response.choices[0]
        msg = choice.message

        used = response.usage.prompt_tokens
        completion = response.usage.completion_tokens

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
                    "СТОП: модель не змогла сформувати правильний виклик"
                )
                return None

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

        # Фінальну відповідь формує виключно модель.
        if not msg.tool_calls:
            logger.info(f"ВІДПОВІДЬ: {msg.content}")
            return msg.content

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
                "content": result
            })

            # Записуємо всі успішні виклики у стан.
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
                    "СТОП: модель не змогла сформувати правильний виклик"
                )
                return None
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
    return None


if __name__ == "__main__":
    run_agent("Потрібен ноутбук для навчання")