"""Агент з перевіркою викликів інструментів перед виконанням."""
import json

from langfuse import observe

import config
from compress import compress_history
from dispatcher import MODEL_ERRORS, call_tool, check_response
from model import call_model
from state import TaskState
from utils.lab_logger import custom_logger


@observe()
def run_agent(task, task_id=None):
    """task – питання користувача
    Повертає текст відповіді або None, якщо вичерпано ліміт."""
    logger = custom_logger(config.LAB_LOGFILE_NAME)
    state = TaskState(task_id or config.RUN_TAG)
    messages = [
        {"role": "system", "content": config.SYSTEM},
        {"role": "user", "content": task},
    ]
    retries = 0

    logger.info(f"\n{'=' * 60}")
    logger.info(f"ЗАДАЧА: {task}")

    for step in range(1, config.MAX_STEPS + 1):
        response, from_cache = call_model(messages, step, logger)
        if response is None:
            return None

        choice = response.choices[0]
        msg = choice.message
        used = response.usage.prompt_tokens
        logger.info(
            f"\n--- крок {step} | помилок поспіль={retries} "
            f"| prompt_tokens={used} "
            f"| completion_tokens={response.usage.completion_tokens}"
            + (" | з кешу" if from_cache else "")
        )

        problem = check_response(choice)
        if problem is not None:
            level, text = problem
            logger.info(f"  рівень   : {level}")
            logger.info(f"  текст    : {msg.content}")
            retries += 1
            if retries > config.MAX_RETRIES:
                logger.info("СТОП: модель не змогла сформувати правильний виклик")
                return None
            if text is not None:
                messages.append({"role": "assistant", "content": msg.content})
                messages.append({"role": "user", "content": text})
            messages = compress_history(messages, task, used, state, logger)
            continue

        if not msg.tool_calls:
            logger.info(f"ВІДПОВІДЬ: {msg.content}")
            return msg.content

        messages.append(msg.model_dump(exclude_none=True))

        model_failed = False
        for call in msg.tool_calls:
            raw_args = call.function.arguments
            if isinstance(raw_args, dict):
                raw_args = json.dumps(raw_args, ensure_ascii=False)
            logger.info(f"  виклик   : {call.function.name}({raw_args})")

            level, result = call_tool(call.function.name, raw_args)
            logger.info(f"  рівень   : {level}")
            logger.info(f"  результат: {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result,
            })
            if level == "ok" and config.USE_STATE:
                state.record(call.function.name, raw_args, result)
            if level in MODEL_ERRORS:
                model_failed = True

        if model_failed:
            retries += 1
            if retries > config.MAX_RETRIES:
                logger.info("СТОП: модель не змогла сформувати правильний виклик")
                return None
        else:
            retries = 0

        messages = compress_history(messages, task, used, state, logger)

    logger.info("СТОП: вичерпано ліміт кроків")
    return None


if __name__ == "__main__":
    run_agent("Які є вправи для спини та скільки коштує розтяжка?")
