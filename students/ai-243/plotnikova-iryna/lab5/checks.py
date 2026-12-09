"""Перевірки змісту аргументів."""
import csv

with open("data/transport.csv", encoding="utf-8") as f:
    ROUTES = [row["route"] for row in csv.DictReader(f)]


def check_meaning(name, args):
    if name == "transport_info":
        if args.route not in ROUTES:
            return (f"Помилка: маршруту '{args.route}' немає в довіднику. "
                    f"Доступні маршрути: {', '.join(ROUTES)}. "
                    "Виправ назву маршруту (називний відмінок, точний збіг) або повідом користувачу, що даних про цей маршрут немає.")
    return None