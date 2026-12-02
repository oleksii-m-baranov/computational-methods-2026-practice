"""Ембединги через Ollama з постійним кешем на диску."""

import hashlib
import json
import os

from openai import OpenAI

import config


client = OpenAI(
    base_url=config.BASE_URL,
    api_key=config.API_KEY,
)

CACHE_PATH = os.path.join(
    config.INDEX_DIR,
    "embeddings_cache.json",
)

_cache = None


def _load_cache():
    """Завантажує кеш ембедингів із диска."""

    global _cache

    if _cache is None:
        _cache = {}

        if os.path.exists(CACHE_PATH):
            with open(
                CACHE_PATH,
                encoding="utf-8",
            ) as f:
                _cache = json.load(f)

    return _cache


def _key(text):
    """Формує унікальний ключ для моделі та тексту."""

    value = config.EMBED_MODEL + "\n" + text

    return hashlib.sha256(
        value.encode("utf-8")
    ).hexdigest()


def embed(texts, batch=16):
    """Повертає ембединги текстів із використанням кешу."""

    if batch <= 0:
        raise ValueError("batch має бути додатним")

    texts = list(texts)
    cache = _load_cache()

    # Унікальні тексти, яких ще немає в кеші
    missing = [
        text
        for text in dict.fromkeys(texts)
        if _key(text) not in cache
    ]

    # Обчислення ембедингів пакетами по 16 текстів
    for start in range(0, len(missing), batch):
        part = missing[start:start + batch]

        response = client.embeddings.create(
            model=config.EMBED_MODEL,
            input=part,
        )

        items = sorted(
            response.data,
            key=lambda item: item.index,
        )

        if len(items) != len(part):
            raise RuntimeError(
                "Кількість ембедингів не відповідає "
                "кількості текстів"
            )

        for text, item in zip(part, items):
            cache[_key(text)] = item.embedding

    # Збереження кешу на диску
    if missing:
        os.makedirs(
            config.INDEX_DIR,
            exist_ok=True,
        )

        with open(
            CACHE_PATH,
            "w",
            encoding="utf-8",
        ) as f:
            json.dump(cache, f)

    # Повернення векторів у початковому порядку
    return [
        cache[_key(text)]
        for text in texts
    ]