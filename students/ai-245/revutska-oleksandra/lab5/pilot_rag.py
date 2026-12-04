"""Пілотна перевірка описів інструмента A/B/C."""

import config
import model

question = (
    "Скільки друкованих книжок можна одночасно взяти додому?"
)

messages = [
    {"role": "system", "content": config.SYSTEM},
    {"role": "user", "content": question},
]

for variant in ["A", "B", "C"]:
    config.DOCS_DESCRIPTION = variant

    print("\n" + "=" * 60, flush=True)
    print(f"DESCRIPTION: {variant}", flush=True)
    print("=" * 60, flush=True)

    response, ok = model.call_model(messages)

    if ok:
        print(response.model_dump_json(indent=2))
    else:
        print("ERROR")

from langfuse import get_client

get_client().flush()