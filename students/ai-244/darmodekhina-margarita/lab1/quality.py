import json
from pathlib import Path
from providers import make_client
from utils.lab_logger import custom_logger

logger = custom_logger("lab1")
BASE_DIR = Path(__file__).resolve().parent

ECOLOGY_TEXT = (
    "У 2024 році місто переробило 42% побутових відходів, вивезло на полігон 58% "
    "і зменшило викиди CO2 на 14 500 тонн порівняно з попереднім роком."
)

TASKS = {
    "1_fact": "У якому році було ухвалено Паризьку кліматичну угоду? Відповідай лише роком.",
    "2_format": (
        "У якому році було ухвалено Паризьку кліматичну угоду? "
        "JSON з ключами: agreement, year, city. Без пояснень, без markdown, лише JSON."
    ),
    "3_summary": f"Стисни текст до двох речень і обов'язково збережи всі числа:\n\n{ECOLOGY_TEXT}",
    "4_code": (
        "Напиши функцію sort_waste(item: str) -> str на Python, яка розподіляє відходи "
        "за ключовими словами ('пластик', 'скло', 'папір', 'органіка', інакше 'змішане'). Лише код."
    ),
    "5_logic": (
        "Полігон приймає 240 тонн відходів щодня, а щоденне ущільнення зменшує об'єм на 25%. "
        "Скільки тонн ущільнених відходів накопичиться за 15 днів? Покажи хід розв'язання."
    ),
    "6_language": (
        "Поясни українською мовою різницю між відновлюваною та невідновлюваною енергетикою "
        "у двох абзацах."
    ),
}


def save_results(results: dict) -> Path:
    out_path = BASE_DIR / "quality.json"
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=2)
    return out_path


def main():
    results = {}
    for provider in ["local_qwen"]:
        client, model = make_client(provider)
        client = client.with_options(timeout=300.0)
        results[model] = {}

        for task_id, prompt in TASKS.items():
            answers = []
            for attempt in range(2):
                try:
                    resp = client.chat.completions.create(
                        model=model,
                        messages=[{"role": "user", "content": prompt}],
                        temperature=0.7,
                    )
                    answers.append(resp.choices[0].message.content)
                except Exception as exc:
                    logger.warning(f"{model} / {task_id} (спроба {attempt + 1}) — помилка: {exc}")
                    answers.append(f"[TIMEOUT/ERROR: {exc}]")

            results[model][task_id] = answers
            out_path = save_results(results)
            logger.info(f"{model} / {task_id} — готово (збережено у {out_path.name})")

    logger.info("Усі 6 завдань оброблено.")


if __name__ == "__main__":
    main()
