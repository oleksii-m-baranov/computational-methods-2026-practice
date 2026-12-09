"""Створює long_task.json: довге питання, правильну відповідь і мінімум викликів.

Запуск: python make_task.py
"""
import json
import re

from tools import calc_budget, transport_info

# Шість позицій для варіанта 7: (назва маршруту, кількість осіб у групі).
ITEMS = [
    ("Кам'янець-Подільський", 2),
    ("Львів", 3),
    ("Одеса", 4),
    ("Бакота", 2),
    ("Чернівці", 3),
    ("Полтава", 5),
]

QUESTION = (
    "Для кожного з шести відрізків маршруту: Кам'янець-Подільський (2 особи), "
    "Львів (3 особи), Одеса (4 особи), Бакота (2 особи), "
    "Чернівці (3 особи), Полтава (5 осіб). "
    "Для кожного по черзі: (а) знайди в корпусі через пошук маршрутів опис маршруту і наведи одним реченням; "
    "(б) знайди в довіднику вартість проїзду; "
    "(в) після отримання вартості проїзду порахуй бюджет на групу із заданої кількості осіб (додаткові витрати 0). "
    "У кінці назви загальний бюджет усіх шести відрізків у гривнях одним числом."
)

MIN_CALLS = 18


def cost_of_one(route, people):
    """Бюджет одного відрізку маршруту: вартість проїзду, помножена на кількість осіб."""
    info = transport_info(route)
    price_match = re.search(r"Вартість проїзду:\s*(\d+(?:\.\d+)?)", info)
    price = float(price_match.group(1))
    budget_text = calc_budget(price, people, 0)
    return float(budget_text.split()[0])


def compute():
    """Правильна відповідь: сума по всіх шести позиціях без виклику моделі."""
    total = 0.0
    for route, people in ITEMS:
        total += cost_of_one(route, people)
    return total


def save_task(total):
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


if __name__ == "__main__":
    task = save_task(compute())
    print("Правильна відповідь:", task["expected"])
    print("Файл long_task.json записано")
