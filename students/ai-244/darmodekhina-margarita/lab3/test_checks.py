"""Модульна перевірка ланцюжка перевірок диспетчера для варіанта 6."""
from dispatcher import call_tool

cases = [
    ("Зламаний JSON", "material_info", '{"material": "шпалери"'),
    ("Неправильний тип", "calc_materials", '{"area": "багато", "coverage_m2": 5, "price": 450}'),
    ("Відсутнє обов'язкове поле", "calc_materials", '{"area": 18, "coverage_m2": 5}'),
    ("Вигадане поле", "material_info", '{"material": "шпалери", "extra_field": 123}'),
    ("Неіснуючий інструмент", "order_master", "{}"),
    ("Заборонена дія", "place_order", '{"material": "шпалери", "quantity": 3}'),
    ("Значення немає в довіднику", "material_info", '{"material": "шпалерка"}'),
    ("Значення поза межами (schema)", "calc_materials", '{"area": -5, "coverage_m2": 5, "price": 450}'),
    ("Значення поза межами (meaning)", "calc_materials", '{"area": 25000, "coverage_m2": 5, "price": 450}'),
]

for label, name, raw in cases:
    level, text = call_tool(name, raw)
    print(f"[{label}] -> {name}({raw})")
    print(f"  рівень: {level}")
    print(f"  текст : {text}\n")
