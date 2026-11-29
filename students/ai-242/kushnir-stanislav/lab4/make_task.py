"""Створює long_task.json: довге питання, правильну відповідь і мінімум викликів.

Запуск:  python make_task.py      (з каталогу lab4, де лежить data/)

Варіант 9 (вибір ноутбука). Шість моделей із кількістю місяців розстрочки.
Для кожної моделі:
  (а) search_laptops   - знайти в корпусі модель за призначенням;
  (б) laptop_info      - знайти в довіднику ціну моделі;
  (в) calc_installment - порахувати щомісячний платіж (переплата 10%).
Підсумок: сума щомісячних платежів за всіма шістьма моделями, грн.
"""
import json
import re

from tools import calc_installment, laptop_info, search_laptops

# (модель з довідника, місяців, слово для пошуку призначення в корпусі)
ITEMS = [
    ("LearnPad 14", 6, "навчання"),
    ("DevBox 16", 8, "тестування"),
    ("TurboPlay G7", 10, "ігри"),
    ("PixelStudio 16", 10, "дизайн"),
    ("WorkMate 14", 12, "мобільна"),
    ("SlimAir 13", 8, "презентації"),
]
OVERPAY = 10            # переплата, %
MIN_CALLS = 18          # шість моделей по три інструменти


def fmt(x):
    x = round(x, 2)
    return str(int(x)) if x == int(x) else f"{x:.2f}".rstrip("0").rstrip(".")


def nums(text):
    return [float(v) for v in re.findall(r"\d+(?:\.\d+)?", text)]


def cost_of_one(model, months):
    price = nums(laptop_info(model))[0]                       # ціна, на складі, гарантія
    return nums(calc_installment(price, months, OVERPAY))[0]  # перше число - платіж на місяць


def build_question():
    models = "; ".join(f"{m}, {mo} міс. (слово для пошуку призначення: {t})" for m, mo, t in ITEMS)
    return (
        f"Для кожної з шести моделей ноутбуків: {models}. "
        "Для кожної: (а) знайди в корпусі модель за словом для пошуку і наведи її назву одним реченням; "
        "(б) знайди в довіднику за назвою моделі її ціну; "
        f"(в) порахуй щомісячний платіж інструментом calc_installment: price = ціна з довідника, "
        f"months = кількість місяців, overpay_percent = {OVERPAY}. "
        "Кожен платіж рахуй окремим викликом calc_installment, самостійно не рахуй. "
        "У кінці назви суму щомісячних платежів за всіма шістьма моделями одним числом у гривнях."
    )


def check_data():
    for model, months, topic in ITEMS:
        if search_laptops(topic).startswith("За запитом"):
            raise SystemExit(f"Пошук '{topic}' нічого не знаходить у корпусі: змініть ITEMS.")
        if laptop_info(model).startswith("Моделі"):
            raise SystemExit(f"Моделі '{model}' немає в довіднику: змініть ITEMS.")
    if len({t for _, _, t in ITEMS}) < len(ITEMS):
        raise SystemExit("Слова для пошуку мають бути різними.")


def compute():
    return sum(cost_of_one(m, mo) for m, mo, _ in ITEMS)


def save_task(total):
    task = {
        "id": "L1",
        "question": build_question(),
        "expected": fmt(total),
        "min_calls": MIN_CALLS,
        "reference": [{"item": f"{m}, {mo} міс.", "search": f"{t} -> {search_laptops(t)}",
                       "info": laptop_info(m), "payment": fmt(cost_of_one(m, mo))} for m, mo, t in ITEMS],
    }
    with open("long_task.json", "w", encoding="utf-8") as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    return task


check_data()
task = save_task(compute())
print("Питання:", task["question"])
print("Правильна відповідь:", task["expected"])
print("Файл long_task.json записано")
