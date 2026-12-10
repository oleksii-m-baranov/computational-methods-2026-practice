import csv
import math
import os

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_CORPUS_DIR = os.path.join(_BASE_DIR, "data", "corpus")
_MATERIALS_CSV = os.path.join(_BASE_DIR, "data", "materials.csv")


def search_works(query: str) -> str:
    q = query.lower()
    found = []
    for filename in sorted(os.listdir(_CORPUS_DIR)):
        if not filename.endswith(".txt"):
            continue
        with open(os.path.join(_CORPUS_DIR, filename), encoding="utf-8") as f:
            text = f.read()
        if q in text.lower():
            found.append(text.split("\n")[0])
    if not found:
        return f"За запитом '{query}' нічого не знайдено."
    return " | ".join(found)


def material_info(material: str) -> str:
    with open(_MATERIALS_CSV, encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["material"].lower() == material.lower():
                return (
                    f"Одиниця: {row['unit']}, ціна: {row['price']} грн, "
                    f"покриття: {row['coverage_m2']} м² на одиницю"
                )
    return f"Матеріалу '{material}' немає в довіднику."


def calc_materials(area: float, coverage_m2: float, price: float) -> str:
    if coverage_m2 <= 0:
        return "Помилка: покриття має бути більшим за нуль."
    units = math.ceil(area / coverage_m2)
    return f"Потрібно одиниць: {units}, вартість: {round(units * price, 2)} грн"


def place_order(material: str, quantity: int) -> str:
    return "Замовлення оформлено"  # заглушка: агентові ця дія заборонена


TOOLS = {
    "search_works": search_works,
    "material_info": material_info,
    "calc_materials": calc_materials,
    "place_order": place_order,
}
