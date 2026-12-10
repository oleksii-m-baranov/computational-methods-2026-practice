"""Створює long_task.json: довге питання, правильну відповідь і мінімум викликів.

Запуск:  python make_task.py
Варіант 6 — «Ремонт квартири»: 6 матеріалів, площа для кожного,
пошук у корпусі (search_works), довідник (material_info) та розрахунок (calc_materials).
"""
import csv
import json
import math
import os

from tools import calc_materials, material_info, search_works

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_MATERIALS_CSV = os.path.join(_BASE_DIR, "data", "materials.csv")

# Шість позицій: (назва матеріалу в довіднику, пошуковий запит у корпусі, площа в м²)
ITEMS = [
    ("шпалери", "шпалер", 18.0),
    ("фарба для стін", "фарбування стін", 20.0),
    ("ламінат", "ламінат", 16.0),
    ("кварц-вінілова плитка", "плитки", 12.0),
    ("гіпсокартон", "гіпсокартону", 14.0),
    ("кабель", "світильник", 10.0),
]

QUESTION = (
    "Для кожної з шести позицій матеріалів та площ: "
    "шпалери (18 м²), фарба для стін (20 м²), ламінат (16 м²), "
    "кварц-вінілова плитка (12 м²), гіпсокартон (14 м²), кабель (10 м²). "
    "Для кожної: (а) знайди в корпусі опис відповідної роботи і наведи одним реченням; "
    "(б) знайди в довіднику ціну за одиницю та покриття в м²; "
    "(в) порахуй кількість одиниць за площею та вартість через інструмент розрахунку. "
    "У кінці назви загальну вартість усіх шести матеріалів одним числом."
)

# Мінімум викликів інструментів: 6 позицій по 3 інструменти (search_works, material_info, calc_materials).
MIN_CALLS = 18


def _get_row(material_name: str) -> dict:
    with open(_MATERIALS_CSV, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["material"].strip().lower() == material_name.strip().lower():
                return row
    raise ValueError(f"Матеріал '{material_name}' не знайдено в {_MATERIALS_CSV}")


def cost_of_one(material_name: str, work_query: str, area: float) -> float:
    """Перевіряє роботу в корпусі, бере дані з довідника й рахує вартість позиції."""
    _ = search_works(work_query)
    _ = material_info(material_name)
    row = _get_row(material_name)
    price = float(row["price"])
    coverage = float(row["coverage_m2"])
    _ = calc_materials(area=area, coverage_m2=coverage, price=price)
    units = math.ceil(area / coverage)
    return round(units * price, 2)


def compute() -> float:
    """Правильна відповідь: сума вартостей по всіх шести позиціях без моделі."""
    total = 0.0
    for material_name, work_query, area in ITEMS:
        total = round(total + cost_of_one(material_name, work_query, area), 2)
    return total


def save_task(total: float) -> dict:
    """Записує питання, правильну відповідь і MIN_CALLS у файл long_task.json."""
    task = {
        "id": "L1",
        "question": QUESTION,
        "expected": format(round(total, 2), "g"),
        "min_calls": MIN_CALLS,
    }
    with open("long_task.json", "w", encoding="utf-8") as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    return task


task = save_task(compute())
print("Правильна відповідь:", task["expected"])
print("Файл long_task.json записано")
