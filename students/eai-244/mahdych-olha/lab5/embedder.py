"""Ембединги через Ollama з кешем на диску (однаковий текст не рахується вдруге)."""
import hashlib
import json
import os

from openai import OpenAI

import config

client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY, timeout=config.REQUEST_TIMEOUT, max_retries=0)
CACHE_PATH = os.path.join(config.INDEX_DIR, "embeddings_cache.json")
_cache = None


def _load_cache():
    global _cache
    if _cache is None:
        _cache = {}
        if os.path.exists(CACHE_PATH):
            with open(CACHE_PATH, encoding="utf-8") as f:
                _cache = json.load(f)
    return _cache


def _key(text):
    return hashlib.sha256((config.EMBED_MODEL + "\n" + text).encode("utf-8")).hexdigest()


def embed(texts, batch=16):
    """Повертає список векторів, по одному на кожен текст."""
    cache = _load_cache()
    missing = [t for t in dict.fromkeys(texts) if _key(t) not in cache]   # унікальні, яких ще немає
    for start in range(0, len(missing), batch):
        part = missing[start:start + batch]
        response = client.embeddings.create(model=config.EMBED_MODEL, input=part)
        if len(response.data) != len(part):
            raise RuntimeError("Неповна відповідь моделі ембедингів")
        for text, item in zip(part, sorted(response.data, key=lambda d: d.index)):
            cache[_key(text)] = item.embedding
        print(f"Ембединги: {min(start + batch, len(missing))}/{len(missing)}", flush=True)
        os.makedirs(config.INDEX_DIR, exist_ok=True)
        temporary = CACHE_PATH + ".tmp"
        with open(temporary, "w", encoding="utf-8") as f:
            json.dump(cache, f)
        os.replace(temporary, CACHE_PATH)
    return [cache[_key(t)] for t in texts]