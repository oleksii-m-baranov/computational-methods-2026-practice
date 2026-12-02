import csv
import os
from pathlib import Path
ROOT = Path(__file__).resolve().parent


def search_recipes(query: str) -> str:
    q = query.lower()
    found = []
    folder = ROOT / "data/corpus"
    for filename in sorted(os.listdir(folder)):
        with open(os.path.join(folder, filename), encoding="utf-8") as f:
            text = f.read()
        if q in text.lower():
            found.append(text)
    if not found:
        return f"За запитом '{query}' нічого не знайдено."
    return " | ".join(found)


def product_info(product: str) -> str:
    with open(ROOT / "data/products.csv", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            if row["product"].lower() == product.lower():
                return (f"Калорійність: {row['kcal_per_100g']} ккал "
                        f"на 100 г, ціна: {row['price_per_kg']} грн/кг")
    return f"Продукту '{product}' немає в довіднику."


def scale_amount(amount: float, base_servings: float,
                 target_servings: float) -> str:
    if base_servings <= 0:
        return "Помилка: кількість порцій має бути більшою за нуль."
    return str(round(amount * target_servings / base_servings, 1))



import config
import rag


def search_docs(query: str) -> str:
    """Векторний пошук за кроком 6 методички."""
    candidates = rag.get_index().search(query, config.TOP_K)
    found = [r for r in candidates if r["score"] >= config.MIN_SCORE]
    rag.TRACE.append({"query": query,
                      "top_score": candidates[0]["score"] if candidates else None,
                      "results": found})
    if not found:
        return "У документах нічого схожого не знайдено."
    return "\n\n".join(f"[{n}] Джерело: {r['source']}\n{r['text']}" for n, r in enumerate(found, 1))

TOOLS = {
    "search_docs": search_docs,
    "search_recipes": search_recipes,
    "product_info": product_info,
    "scale_amount": scale_amount,
}


def place_order(product: str) -> str:
    return "Замовлення оформлено"

TOOLS["place_order"] = place_order

