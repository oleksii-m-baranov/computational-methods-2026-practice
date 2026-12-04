from langfuse import observe
from langfuse.openai import OpenAI

import config
from dispatcher import MODEL_ERRORS, call_tool, check_response
from schemas import SCHEMAS
from utils.lab_logger import custom_logger

client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY)
logger = custom_logger(config.LAB_LOGFILE_NAME)


@observe()
def run_agent(task):
    messages = [
        {"role": "system", "content": config.SYSTEM},
        {"role": "user", "content": task},
    ]
    retries = 0

    logger.info(f"\n{'=' * 60}")
    logger.info(f"??????: {task}")

    for step in range(1, config.MAX_STEPS + 1):
        response = client.chat.completions.create(
            model=config.MODEL,
            messages=messages,
            tools=SCHEMAS,
            temperature=config.TEMPERATURE,
        )
        choice = response.choices[0]
        msg = choice.message

        logger.info(
            f"\n--- ???? {step} | ??????? ???????={retries} "
            f"| prompt_tokens={response.usage.prompt_tokens}"
        )

        problem = check_response(choice)
        if problem is not None:
            level, text = problem
            logger.info(f"  ??????   : {level}")
            logger.info(f"  ?????    : {msg.content}")
            retries += 1
            if retries > config.MAX_RETRIES:
                logger.info("????: ?????? ?? ???? ?????????? ????????? ??????")
                return None
            if text is not None:
                messages.append({"role": "assistant", "content": msg.content or ""})
                messages.append({"role": "user", "content": text})
            continue

        if not msg.tool_calls:
            logger.info(f"?????????: {msg.content}")
            return msg.content

        messages.append(msg)

        model_failed = False
        for call in msg.tool_calls:
            logger.info(f"  ??????   : {call.function.name}({call.function.arguments})")
            level, result = call_tool(call.function.name, call.function.arguments)
            logger.info(f"  ??????   : {level}")
            logger.info(f"  ?????????: {result}")
            messages.append({
                "role": "tool",
                "tool_call_id": call.id,
                "content": result,
            })
            if level in MODEL_ERRORS:
                model_failed = True

        if model_failed:
            retries += 1
            if retries > config.MAX_RETRIES:
                logger.info("????: ?????? ?? ???? ?????????? ????????? ??????")
                return None
        else:
            retries = 0

    logger.info("????: ????????? ????? ??????")
    return None
