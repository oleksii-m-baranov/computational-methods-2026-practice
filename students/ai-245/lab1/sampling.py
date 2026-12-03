from providers import make_client

client, model = make_client("local")
CREATIVE = "Назва платформи взаємного навчання студентів"
FACTUAL = "Рік відкриття пеніциліну Флемінгом"


def run(prompt, n=5, **params):
    answers = []
    for _ in range(n):
        r = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            **params,
        )
        answers.append((r.choices[0].message.content or "").strip())
    return answers


print("=== CREATIVE: temperature ===")
for t in [0.0, 0.7, 1.5]:
    ans = run(CREATIVE, n=5, temperature=t)
    print(f"t={t}: unique={len(set(ans))}/5 -> {ans}")

print("\n=== CREATIVE: top_p (t=0.7) ===")
for p in [0.1, 0.5, 1.0]:
    ans = run(CREATIVE, n=5, temperature=0.7, top_p=p)
    print(f"top_p={p}: unique={len(set(ans))}/5 -> {ans}")

print("\n=== FACTUAL: temperature 0.0 vs 1.5 ===")
for t in [0.0, 1.5]:
    ans = run(FACTUAL, n=5, temperature=t)
    print(f"t={t}: {ans}")

print("\n=== REPRODUCIBILITY (n=10, t=0.0) ===")
rep = run(FACTUAL, n=10, temperature=0.0)
print("unique:", len(set(rep)), "| all_same:", len(set(rep)) == 1)
