"""Створює long_task.json: довге питання, правильну відповідь і мінімум викликів.

Запуск:  python make_task.py      (з каталогу lab4, де лежить data/)

Варіант 3 (доставка посилок). Шість посилок: (місто, вага в кг, тип вантажу).
Для кожної посилки:
  (а) search_rules - знайти в корпусі правило за типом вантажу;
  (б) tariff_info  - знайти в довіднику тариф міста (ціна за кг і мінімальна вартість);
  (в) calc_price   - порахувати вартість доставки.
Підсумок: загальна вартість доставки всіх шести посилок, грн.
"""
import json
import re

from tools import calc_price, search_rules, tariff_info

# (місто, вага кг, слово для пошуку правила в корпусі)
ITEMS = [
    ("Київ", 5, "скло"),
    ("Львів", 8, "документи"),
    ("Харків", 6, "взуття"),
    ("Одеса", 10, "рідини"),
    ("Дніпро", 12, "одяг"),
    ("Запоріжжя", 7, "електроніка"),
]
MIN_CALLS = 18          # шість посилок по три інструменти


def fmt(x):
    """Число як текст без зайвих нулів: 142.5, 1400."""
    x = round(x, 2)
    return str(int(x)) if x == int(x) else f"{x:.2f}".rstrip("0").rstrip(".")


def nums(text):
    return [float(v) for v in re.findall(r"\d+(?:\.\d+)?", text)]


def cost_of_one(city, weight):
    """Вартість доставки однієї посилки: той самий ланцюжок, що й в агента."""
    price, _, min_price = nums(tariff_info(city))             # ціна за кг, термін, мінімум
    return nums(calc_price(weight, price, min_price))[0]


def build_question():
    parcels = "; ".join(f"{c} {w} кг (тип вантажу для пошуку: {t})" for c, w, t in ITEMS)
    return (
        f"Для кожної з шести посилок: {parcels}. "
        "Для кожної: (а) знайди в правилах доставки правило за типом вантажу і наведи його назву одним реченням; "
        "(б) знайди в довіднику тариф міста: ціну за кг і мінімальну вартість; "
        "(в) порахуй вартість доставки інструментом calc_price: weight = вага посилки, "
        "price_per_kg і min_price з довідника. Кожну вартість рахуй окремим викликом calc_price, самостійно не рахуй. "
        "У кінці назви загальну вартість доставки всіх шести посилок одним числом у гривнях."
    )


def check_data():
    for city, weight, topic in ITEMS:
        if search_rules(topic).startswith("За запитом"):
            raise SystemExit(f"Пошук '{topic}' нічого не знаходить у корпусі: змініть ITEMS.")
        if tariff_info(city).startswith("Міста"):
            raise SystemExit(f"Міста '{city}' немає в довіднику: змініть ITEMS.")
    if len({t for _, _, t in ITEMS}) < len(ITEMS):
        raise SystemExit("Слова для пошуку мають бути різними.")


def compute():
    return sum(cost_of_one(c, w) for c, w, _ in ITEMS)


def save_task(total):
    task = {
        "id": "L1",
        "question": build_question(),
        "expected": fmt(total),
        "min_calls": MIN_CALLS,
        # довідка для ручної перевірки логів; агент її не бачить
        "reference": [{"item": f"{c} {w} кг", "search": f"{t} -> {search_rules(t)}",
                       "tariff": tariff_info(c), "cost": fmt(cost_of_one(c, w))} for c, w, t in ITEMS],
    }
    with open("long_task.json", "w", encoding="utf-8") as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    return task


check_data()
task = save_task(compute())
print("Питання:", task["question"])
print("Правильна відповідь:", task["expected"])
print("Файл long_task.json записано")
