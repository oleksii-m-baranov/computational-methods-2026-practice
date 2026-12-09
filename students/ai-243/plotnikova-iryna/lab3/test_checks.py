"""Перевірка ланцюжка перевірок диспетчера (Таблиця 2)."""
from dispatcher import call_tool

cases = [
    ("Зламаний JSON", "transport_info", '{"route": "Львів"'),
    ("Неправильний тип", "calc_budget", '{"price_per_person": "дорого", "people": 3, "extra": 500}'),
    ("Відсутнє обов'язкове поле", "calc_budget", '{"price_per_person": 420, "people": 3}'),
    ("Вигадане поле", "transport_info", '{"route": "Львів", "date": "субота"}'),
    ("Неіснуючий інструмент", "delete_all", '{}'),
    ("Заборонена дія", "buy_ticket", '{"route": "Львів"}'),
    ("Значення немає в довіднику", "transport_info", '{"route": "Париж"}'),
    ("Значення поза межами", "calc_budget", '{"price_per_person": 0, "people": 3, "extra": 500}'),
]

for title, name, raw in cases:
    level, text = call_tool(name, raw)
    print(f"=== {title} ===")
    print(f"Рівень: {level}\n{text}\n")