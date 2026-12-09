import json
from openai import OpenAI

import config
from arguments import ARGS

client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY)
schema = ARGS["calc_budget"].model_json_schema()

questions = [
    "Порахуй бюджет поїздки на 4 людини, квиток по 350 грн, додатково 400 грн на їжу.",
    "Скільки коштуватиме поїздка вдвох, якщо проїзд 500 грн з кожного, без додаткових витрат?",
    "Порахуй бюджет на мінус 3 людини, ціна квитка 0 грн, додатково 200 грн.",
]

for q in questions:
    print(f"=== Запит: {q} ===")
    response = client.chat.completions.create(
        model=config.MODEL,
        messages=[{"role": "user", "content": q}],
        response_format={"type": "json_schema",
                         "json_schema": {"name": "args", "schema": schema}},
    )
    text = response.choices[0].message.content
    print("Відповідь моделі:", text)
    try:
        validated = ARGS["calc_budget"].model_validate_json(text)
        print("Pydantic OK:", validated, "\n")
    except Exception as e:
        print("Pydantic ERROR:", e, "\n")