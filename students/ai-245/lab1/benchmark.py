import csv
import statistics
import time
from providers import make_client


def measure(client, model, prompt):
    t_start = time.perf_counter()
    first_token_at = None
    parts = []
    try:
        stream = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            stream=True,
        )
        for chunk in stream:
            delta = getattr(chunk.choices[0], "delta", None) if chunk.choices else None
            piece = getattr(delta, "content", None) if delta else None
            if piece:
                if first_token_at is None:
                    first_token_at = time.perf_counter()
                parts.append(piece)
        t_end = time.perf_counter()
        text = "".join(parts)
        ttft = round((first_token_at or t_end) - t_start, 3)
        total = round(t_end - t_start, 3)
        cps = round(len(text) / total, 1) if total > 0 else 0.0
        return {"ttft_s": ttft, "total_s": total, "chars": len(text), "chars_per_s": cps, "ok": True}
    except Exception as e:
        return {"ttft_s": "ERROR", "total_s": "ERROR", "chars": 0, "chars_per_s": "ERROR", "ok": False, "err": str(e)}


PROMPTS = {
    "short": "Столиця Канади?",
    "medium": "Поясни в одному абзаці, що таке рекурсія.",
    "long": "Напиши інструкцію з 10 пунктів, як організувати резервне копіювання даних.",
}

rows = []
for provider in ["local", "cloud"]:
    client, model = make_client(provider)
    print(f"--- Provider: {provider} ({model}) ---")
    measure(client, model, "розігрів")
    for name, prompt in PROMPTS.items():
        runs = [measure(client, model, prompt) for _ in range(3)]
        ok_runs = [r for r in runs if r["ok"]]
        if len(ok_runs) == 3:
            row = {
                "provider": provider,
                "model": model,
                "prompt": name,
                "ttft_s": statistics.median(r["ttft_s"] for r in ok_runs),
                "total_s": statistics.median(r["total_s"] for r in ok_runs),
                "chars_per_s": statistics.median(r["chars_per_s"] for r in ok_runs),
            }
        else:
            err_msg = next((r.get("err", "")[:60] for r in runs if not r["ok"]), "ERROR")
            row = {
                "provider": provider,
                "model": model,
                "prompt": name,
                "ttft_s": "ERROR",
                "total_s": "ERROR",
                "chars_per_s": err_msg or "ERROR",
            }
        rows.append(row)
        print(row)

with open("results.csv", "w", newline="", encoding="utf-8") as f:
    writer = csv.DictWriter(f, fieldnames=["provider", "model", "prompt", "ttft_s", "total_s", "chars_per_s"])
    writer.writeheader()
    writer.writerows(rows)

print("Збережено results.csv")
