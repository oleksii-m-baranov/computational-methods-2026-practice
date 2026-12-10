import csv
import statistics
import time
from pathlib import Path
from providers import make_client
from utils.lab_logger import custom_logger

logger = custom_logger("lab1")
BASE_DIR = Path(__file__).resolve().parent

PROMPTS = {
    "short": "Столиця Мексики?",
    "medium": "Поясни в одному абзаці, що таке рекурсія.",
    "long": "Напиши інструкцію з 10 пунктів, як задокументувати проєкт.",
}


def measure(client, model: str, prompt: str) -> dict:
    """Один вимір: повертає TTFT, загальний час, кількість символів і швидкість."""
    t_start = time.perf_counter()
    first_token_at = None
    parts = []

    stream = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        stream=True,
    )

    for chunk in stream:
        if not chunk.choices:
            continue
        delta = chunk.choices[0].delta
        piece = getattr(delta, "content", None)
        if piece:
            if first_token_at is None:
                first_token_at = time.perf_counter()
            parts.append(piece)

    t_end = time.perf_counter()
    text = "".join(parts)
    total_s = max(t_end - t_start, 1e-6)
    ttft_s = (first_token_at - t_start) if first_token_at is not None else total_s

    return {
        "ttft_s": round(ttft_s, 3),
        "total_s": round(total_s, 3),
        "chars": len(text),
        "chars_per_s": round(len(text) / total_s, 1),
    }


def main():
    rows = []
    for provider in ["local_llama", "local_qwen", "cloud"]:
        try:
            client, model = make_client(provider)
            if provider == "cloud" and not getattr(client, "api_key", None):
                logger.warning("Провайдер 'cloud' пропущено: не задано API-ключ у .env")
                continue

            logger.info(f"Провайдер: {provider}, модель: {model} — прогрів...")
            measure(client, model, "розігрів")

            for name, prompt in PROMPTS.items():
                runs = [measure(client, model, prompt) for _ in range(3)]
                row = {
                    "provider": provider,
                    "model": model,
                    "prompt": name,
                    "ttft_s": statistics.median(r["ttft_s"] for r in runs),
                    "total_s": statistics.median(r["total_s"] for r in runs),
                    "chars_per_s": statistics.median(r["chars_per_s"] for r in runs),
                }
                rows.append(row)
                logger.info(f"Результат: {row}")
        except Exception as exc:
            logger.warning(f"Провайдер '{provider}' пропущено через помилку: {exc}")

    csv_path = BASE_DIR / "results.csv"
    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=["provider", "model", "prompt", "ttft_s", "total_s", "chars_per_s"])
        writer.writeheader()
        writer.writerows(rows)

    logger.info(f"Збережено {len(rows)} рядків у {csv_path}")


if __name__ == "__main__":
    main()
