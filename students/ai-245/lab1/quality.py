import json
import time
from providers import make_client

TEXT = (
    "Пеніцилін був відкритий Александром Флемінгом у 1928 році, а масове "
    "виробництво антибіотиків почалося у 1940-х роках. За оцінками ВООЗ, "
    "антибіотики врятували сотні мільйонів життів у світі. Водночас "
    "неправильне застосування препаратів призводить до стійкості бактерій у "
    "десятках відсотків випадків. У клінічних дослідженнях ліків часто беруть "
    "участь від 100 до 5000 пацієнтів. Раціональна терапія допомагає знизити "
    "ризик ускладнень і скоротити тривалість лікування."
)

TASKS = {
    "1_fact": "Рік відкриття пеніциліну Флемінгом. Відповідай лише роком.",
    "2_format": "JSON: discovery, year, scientist для відкриття пеніциліну. Без пояснень, без markdown, лише JSON.",
    "3_summary": "Стисни наступний текст до двох речень, збережи всі числа:\n\n" + TEXT,
    "4_code": "Напиши функцію bmi(weight_kg, height_m) з категорією. Лише код.",
    "5_logic": "40 пацієнтів, 18 з температурою, 15 з кашлем, 7 з обома. У скількох немає симптомів? Покажи хід розв'язання.",
    "6_language": "Чим вірус відрізняється від бактерії. Поясни українською, два абзаци.",
}

_, cloud_model = make_client("cloud")
targets = [
    ("local", "llama3.2:3b"),
    ("local", "qwen3:4b"),
    ("cloud", cloud_model),
]

results = {}
for provider, model in targets:
    client, _ = make_client(provider)
    results[model] = {}
    for task_id, prompt in TASKS.items():
        answers = []
        for attempt in range(2):
            try:
                r = client.chat.completions.create(
                    model=model,
                    messages=[{"role": "user", "content": prompt}],
                    temperature=0.7,
                )
                answers.append(r.choices[0].message.content)
            except Exception as e:
                answers.append(f"ERROR: {e}")
                print(f"Помилка: {model} / {task_id} / спроба {attempt + 1}: {e}")
            if provider == "cloud":
                time.sleep(2)
        results[model][task_id] = answers
        print(f"{model} / {task_id} — готово")

with open("quality.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("Збережено quality.json")
