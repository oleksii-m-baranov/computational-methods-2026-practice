"""Додаткове завдання: запобігання помилкам на сервері (Structured Output)."""
from typing import Literal

from openai import OpenAI
from pydantic import BaseModel, ConfigDict, Field, ValidationError

import config
from arguments import ARGS
from checks import VACCINES

client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY)


class StrictVaccineArgs(BaseModel):
    """Те саме, що VaccineArgs, але назва щеплення обмежена переліком з довідника."""
    model_config = ConfigDict(extra="forbid")
    # Literal будується з data/vaccines.csv, тому перелік завжди збігається з довідником
    vaccine: Literal[tuple(VACCINES)] = Field(description="Назва щеплення з довідника")


def run_structured(label, schema_model, prompt):
    schema = schema_model.model_json_schema()
    response = client.chat.completions.create(
        model=config.MODEL,
        messages=[{"role": "user", "content": prompt}],
        response_format={
            "type": "json_schema",
            "json_schema": {"name": "args", "schema": schema},
        },
        temperature=0,
    )
    text = response.choices[0].message.content
    print(f"=== {label} ===")
    print("Запит :", prompt)
    print("Відповідь моделі:", text)
    try:
        parsed = schema_model.model_validate_json(text)
        print("Pydantic перевірка: OK ->", parsed)
    except ValidationError as e:
        print("Pydantic перевірка: ПОМИЛКА ->", e.errors()[0]["msg"])
    print()


if __name__ == "__main__":
    print("Щеплення в довіднику:", ", ".join(VACCINES), "\n")

    # 1. Різні формулювання для calc_food (FoodArgs)
    prompts = [
        "Скільки корму треба коту вагою 5 кг на 30 днів? Сформуй аргументи для розрахунку корму.",
        "Мій кіт важить чотири з половиною кілограми, скільки грамів корму піде за два тижні, норма 30 г на кг?",
        "Кіт 6 кг, купую корм на місяць. Порахуй, скільки його треба.",
    ]
    for i, p in enumerate(prompts, 1):
        run_structured(f"Тест calc_food #{i}", ARGS["calc_food"], p)

    # 2. Значення поза межами схеми (le=15 для weight_kg)
    run_structured(
        "Тест межі числа (вага 500 кг)",
        ARGS["calc_food"],
        "Скільки корму треба коту вагою 500 кг на 30 днів? Сформуй аргументи для розрахунку корму.",
    )

    # 3. Щеплення, якого немає в довіднику, а отже і в Literal
    run_structured(
        "Тест значення поза Literal (щеплення від лептоспірозу)",
        StrictVaccineArgs,
        "Скільки коштує щеплення від лептоспірозу? Сформуй аргументи для пошуку в довіднику щеплень.",
    )
