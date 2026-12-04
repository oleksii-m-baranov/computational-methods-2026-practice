import time
from providers import make_client

QUESTION = "Поясни різницю між компілятором та інтерпретатором. Коротко."

for name in ["local", "cloud"]:
    client, model = make_client(name)
    t0 = time.perf_counter()
    response = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": QUESTION}],
        temperature=0.7,
    )
    elapsed = time.perf_counter() - t0
    text = (response.choices[0].message.content or "").strip()
    print(f"===== {name.upper()} ({model}) =====")
    print(text)
    print(f"Час: {elapsed:.2f} с | Довжина: {len(text)}")
    print(response.usage)
    print()
