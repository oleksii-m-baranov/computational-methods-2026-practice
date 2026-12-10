import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv()

PROVIDERS = {
    "local_llama": {
        "base_url": "http://localhost:11434/v1",
        "api_key": "ollama",
        "model": "llama3.2:3b",
    },
    "local_qwen": {
        "base_url": "http://localhost:11434/v1",
        "api_key": "ollama",
        "model": "qwen3:4b",
    },
    "cloud": {
        "base_url": os.getenv("CLOUD_BASE_URL", "https://generativelanguage.googleapis.com/v1beta/openai/"),
        "api_key": os.getenv("CLOUD_API_KEY") or os.getenv("GOOGLE_GEMINI_API_KEY"),
        "model": os.getenv("CLOUD_MODEL", "gemini-2.5-flash"),
    },
}


def make_client(name: str):
    """Повертає (client, model) для обраного провайдера з PROVIDERS."""
    if name not in PROVIDERS:
        raise ValueError(f"Невідомий провайдер: {name}. Доступні: {list(PROVIDERS.keys())}")
    cfg = PROVIDERS[name]
    client = OpenAI(base_url=cfg["base_url"], api_key=cfg["api_key"])
    return client, cfg["model"]
