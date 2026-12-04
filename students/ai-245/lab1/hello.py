from providers import make_client

USER = "Поясни різницю між компілятором та інтерпретатором."
SYSTEMS = [
    ("лаконічний асистент", "Ти лаконічний технічний асистент."),
    ("українською, 2 речення", "Відповідай лише українською, максимум двома реченнями."),
]

for model in ["llama3.2:3b", "qwen3:4b"]:
    client, _ = make_client("local")
    for label, sys_prompt in SYSTEMS:
        r = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "system", "content": sys_prompt},
                {"role": "user", "content": USER},
            ],
            temperature=0.7,
        )
        text = (r.choices[0].message.content or "").strip()
        print(f"=== {model} | {label} ===")
        print(f"LEN: {len(text)} | USAGE: {r.usage}")
        print(text)
        print()
