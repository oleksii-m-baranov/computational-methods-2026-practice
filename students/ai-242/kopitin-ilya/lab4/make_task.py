"""Створює long_task.json: довге питання, правильну відповідь і мінімум викликів.

Запуск:  python make_task.py      (з каталогу lab4, де лежить data/)

Варіант 8 (обслуговування авто). Шість робіт із кількістю деталей.
Для кожної роботи:
  (а) search_service - знайти в корпусі роботу за ключовим словом;
  (б) price_info     - знайти в прайсі ціну роботи і ціну деталі;
  (в) calc_total     - порахувати вартість: робота + деталь * кількість.
Підсумок: сумарна вартість усіх шести робіт, грн.
"""
import json
import re

from tools import calc_total, price_info, search_service

# (повна назва роботи з прайсу, кількість деталей, слово для пошуку в корпусі)
ITEMS = [
    ("заміна масла", 4, "масла"),
    ("заміна свічок запалювання", 4, "свічок"),
    ("заміна гальмівних колодок", 2, "колодок"),
    ("заміна амортизаторів", 2, "амортизаторів"),
    ("заміна акумулятора", 1, "акумулятора"),
    ("заміна ременя ГРМ", 1, "ременя"),
]
MIN_CALLS = 18          # шість робіт по три інструменти


def fmt(x):
    x = round(x, 2)
    return str(int(x)) if x == int(x) else f"{x:.2f}".rstrip("0").rstrip(".")


def nums(text):
    return [float(v) for v in re.findall(r"\d+(?:\.\d+)?", text)]


def cost_of_one(service, qty):
    work, part, _ = nums(price_info(service))                 # робота, деталь, нормо-годин
    return nums(calc_total(work, part, qty))[0]


def build_question():
    works = "; ".join(f"{s} (кількість деталей: {q}, слово для пошуку: {t})" for s, q, t in ITEMS)
    return (
        f"Для кожної з шести робіт: {works}. "
        "Для кожної: (а) знайди в корпусі роботу за словом для пошуку і наведи її назву одним реченням; "
        "(б) знайди в прайсі за повною назвою роботи ціну роботи і ціну деталі; "
        "(в) порахуй вартість інструментом calc_total: work_price і part_price з прайсу, "
        "quantity = кількість деталей. Кожну вартість рахуй окремим викликом calc_total, самостійно не рахуй. "
        "У кінці назви сумарну вартість усіх шести робіт одним числом у гривнях."
    )


def check_data():
    for service, qty, topic in ITEMS:
        if search_service(topic).startswith("За запитом"):
            raise SystemExit(f"Пошук '{topic}' нічого не знаходить у корпусі: змініть ITEMS.")
        if price_info(service).startswith("Роботи"):
            raise SystemExit(f"Роботи '{service}' немає в прайсі: змініть ITEMS.")
    if len({t for _, _, t in ITEMS}) < len(ITEMS):
        raise SystemExit("Слова для пошуку мають бути різними.")


def compute():
    return sum(cost_of_one(s, q) for s, q, _ in ITEMS)


def save_task(total):
    task = {
        "id": "L1",
        "question": build_question(),
        "expected": fmt(total),
        "min_calls": MIN_CALLS,
        "reference": [{"item": f"{s} x{q}", "search": f"{t} -> {search_service(t)}",
                       "price": price_info(s), "cost": fmt(cost_of_one(s, q))} for s, q, t in ITEMS],
    }
    with open("long_task.json", "w", encoding="utf-8") as f:
        json.dump(task, f, ensure_ascii=False, indent=2)
    return task


check_data()
task = save_task(compute())
print("Питання:", task["question"])
print("Правильна відповідь:", task["expected"])
print("Файл long_task.json записано")
