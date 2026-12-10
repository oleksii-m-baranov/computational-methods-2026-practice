"""Перевірки змісту аргументів."""
import csv
import os

_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_MATERIALS_CSV = os.path.join(_BASE_DIR, "data", "materials.csv")

with open(_MATERIALS_CSV, encoding="utf-8") as f:
    MATERIALS = {row["material"].strip().lower() for row in csv.DictReader(f)}


def check_meaning(name, args):
    if name == "material_info":
        mat = args.material.strip().lower()
        if mat not in MATERIALS:
            return (
                f"Помилка: матеріалу '{args.material}' немає в довіднику. "
                "Уточни точну назву матеріалу в запиті або перевір назву роботи через search_works "
                "та повідом користувачу, що такого матеріалу немає в довіднику."
            )
    elif name == "calc_materials":
        if args.area > 10000:
            return (
                f"Помилка: площа {args.area} м² виглядає некоректною для ремонту квартири. "
                "Перевір площу в запиті користувача або уточни значення."
            )
    return None
