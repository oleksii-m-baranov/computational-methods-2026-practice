"""Описи інструментів для моделі, згенеровані з класів аргументів."""

import config
from arguments import ARGS

DESCRIPTIONS = {
    "search_routes": (
        "Шукає маршрути вихідного дня за типом відпочинку або назвою місця. "
        "Використовуй, коли користувач описує, куди або як хоче поїхати. "
        "Передавай лише {'query': '<1-2 слова>'}."
    ),
    "transport_info": (
        "Шукає маршрут у довіднику транспорту за точною назвою, повертає вартість "
        "проїзду на 1 особу, час у дорозі та кількість рейсів на день. "
        "Викликай ПЕРШИМ для кожного маршруту, щоб дізнатися ціну. "
        "Передавай лише {'route': '<назва маршруту>'}; НЕ передавай 'from' і 'to'."
    ),
    "calc_budget": (
        "Обчислює загальний бюджет поїздки на групу. "
        "Викликай ТІЛЬКИ ПІСЛЯ transport_info, коли відома реальна ціна з довідника. "
        "Передавай лише три числа без null: price_per_person (> 0), "
        "people (ціле > 0), extra (>= 0)."
    ),
}

SCHEMAS = []
for name in config.ALLOWED:
    if name in ARGS:
        SCHEMAS.append({
            "type": "function",
            "function": {
                "name": name,
                "description": DESCRIPTIONS[name],
                "parameters": ARGS[name].model_json_schema(),
            },
        })