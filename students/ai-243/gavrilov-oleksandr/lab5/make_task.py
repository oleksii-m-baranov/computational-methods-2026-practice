"""Generate a data-dependent long task and its expected checks."""
import ast
import json
from math import ceil
from pathlib import Path

from tools import calc_calories, schedule_info, search_exercises


MUSCLE_GROUPS = ["спина", "ноги", "груди", "руки", "прес"]
BACK_ACTIVITIES = ["силове", "розтяжка", "кардіо"]
ABS_ACTIVITIES = ["йога", "пілатес", "функціональне", "стретчинг"]
WEIGHT_KG = 70
MET = 5.0

TASK = (
    "Склади довідник клубу з вправами, доступними слотами занять і "
    "розрахунком калорій. Виконуй етапи послідовно: кожен наступний етап "
    "починай лише після отримання результатів усіх викликів попереднього. "
    "У межах одного етапу його незалежні виклики можна надіслати разом, але "
    "не змішуй виклики різних етапів в одному раунді.\n\n"
    "Етап 1: виклич search_exercises(query) для груп «спина», «ноги», "
    "«груди», «руки», «прес» — саме цими словами. За результатами порахуй "
    "кількість знайдених вправ для кожної групи.\n\n"
    "Етап 2 — тільки після Етапу 1: перевір ОБИДВІ умови незалежно одна "
    "від одної, обов'язково виконай гілку для «спина» та окремо гілку для "
    "«прес»; не зупиняйся після першої умови. Якщо для «спина» знайдено 3 "
    "або більше "
    "вправ, виклич schedule_info(activity) для «силове», «розтяжка», "
    "«кардіо»; інакше — для «бокс». Якщо для «прес» знайдено рівно 2 "
    "вправи, виклич schedule_info(activity) для «йога», «пілатес», "
    "«функціональне», «стретчинг»; інакше — для «плавання». Застосуй обидва "
    "правила: для поточного корпусу очікуються 3 вправи для «спина» і 2 для "
    "«прес», тобто всі сім реальних занять: «силове», «розтяжка», «кардіо», "
    "«йога», «пілатес», «функціональне», «стретчинг». Етап 2 має містити "
    "сім викликів schedule_info. Отримай результати всіх вибраних викликів "
    "цього етапу, перш ніж продовжити.\n\n"
    "Етап 3 — тільки після Етапу 2: для кожного заняття, для якого отримано "
    "час початку, виклич calc_calories(minutes, weight_kg=70, met=5.0). "
    "Якщо час початку раніше 19:00, передай minutes=45; якщо о 19:00 або "
    "пізніше — minutes=60. Для поточних семи занять зроби рівно сім "
    "викликів calc_calories, по одному для кожного отриманого слота. "
    "Дочекайся всіх результатів розрахунку.\n\n"
    "Етап 4: підготуй структурований звіт українською звичайним текстом без "
    "JSON-блоків. Наведи всі знайдені вправи та їхні рівні, інструкції й "
    "застереження; для кожного заняття — день, час і тренера з інструмента "
    "schedule_info (познач результат як один доступний слот, а не повний "
    "тижневий розклад); також наведи отримані значення калорій для кожного "
    "заняття. Подай кожне заняття окремим рядком, де разом зазначені його "
    "назва, слот, тренер і калорії. Не вигадуй відсутні дані."
)


def exercise_result(query):
    result = search_exercises(query)
    if "нічого не знайдено" in result.lower():
        raise ValueError(f"No corpus results for {query!r}")

    matching_texts = []
    for path in sorted(Path("data/corpus").glob("*.txt")):
        text = path.read_text(encoding="utf-8")
        if query.lower() in text.lower():
            matching_texts.append(text)

    if not matching_texts or any(text not in result for text in matching_texts):
        raise ValueError(f"Corpus search result is incomplete for {query!r}")
    titles = [text.splitlines()[0] for text in matching_texts]
    return result, titles


def schedule_result(activity):
    result = schedule_info(activity)
    if not result.startswith("День: "):
        raise ValueError(f"No schedule result for {activity!r}: {result}")

    day_and_time, trainer = result[len("День: "):].split(", тренер: ", 1)
    day, time = day_and_time.split(", час: ", 1)
    day_stems = {"середа": "серед"}
    trainer_stems = {"Марина": "Марин", "Андрій": "Андрі"}
    phrases = [
        day_stems.get(day, day),
        time,
        trainer_stems.get(trainer, trainer),
    ]
    return result, phrases, time


def minutes_for_start(time):
    hour, minute = (int(part) for part in time.split(":"))
    return 45 if (hour, minute) < (19, 0) else 60


def build_task():
    expected_tools = []
    checks = []
    exercise_counts = {}

    for group in MUSCLE_GROUPS:
        _, titles = exercise_result(group)
        exercise_counts[group] = len(titles)
        expected_tools.append({
            "stage": 1,
            "tool": "search_exercises",
            "arguments": {"query": group},
        })
        checks.append({
            "id": f"exercises:{group}",
            "required_phrases": titles,
        })

    schedule_activities = []
    schedule_activities.extend(
        BACK_ACTIVITIES if exercise_counts["спина"] >= 3 else ["бокс"]
    )
    schedule_activities.extend(
        ABS_ACTIVITIES if exercise_counts["прес"] == 2 else ["плавання"]
    )

    schedule_results = {}
    for activity in schedule_activities:
        result, phrases, time = schedule_result(activity)
        schedule_results[activity] = (result, time)
        expected_tools.append({
            "stage": 2,
            "tool": "schedule_info",
            "arguments": {"activity": activity},
        })
        checks.append({
            "id": f"schedule:{activity}",
            "anchor": activity,
            "required_phrases": phrases,
        })

    for activity in schedule_activities:
        _, time = schedule_results[activity]
        minutes = minutes_for_start(time)
        arguments = {
            "minutes": minutes,
            "weight_kg": WEIGHT_KG,
            "met": MET,
        }
        expected_calories = calc_calories(**arguments)
        expected_tools.append({
            "stage": 3,
            "tool": "calc_calories",
            "arguments": arguments,
        })
        checks.append({
            "id": f"calories:{activity}",
            "anchor": activity,
            "required_phrases": [expected_calories],
        })

    return {
        "id": "L1",
        "task": TASK,
        "question": TASK,
        "exercise_counts": exercise_counts,
        "expected_tool_calls": len(expected_tools),
        "expected_tools": expected_tools,
        "checks": checks,
    }


def read_system_prompt():
    config_tree = ast.parse(Path("config.py").read_text(encoding="utf-8"))
    for node in config_tree.body:
        if isinstance(node, ast.Assign) and any(
            isinstance(target, ast.Name) and target.id == "SYSTEM"
            for target in node.targets
        ):
            return ast.literal_eval(node.value)
    raise ValueError("SYSTEM prompt not found in config.py")


def expected_tool_result(item):
    arguments = item["arguments"]
    if item["tool"] == "search_exercises":
        return search_exercises(arguments["query"])
    if item["tool"] == "schedule_info":
        return schedule_info(arguments["activity"])
    if item["tool"] == "calc_calories":
        return calc_calories(**arguments)
    raise ValueError(f"Unexpected tool in task plan: {item['tool']}")


def estimate_context_chars(task):
    messages = [
        {"role": "system", "content": read_system_prompt()},
        {"role": "user", "content": task["task"]},
    ]

    for stage in (1, 2, 3):
        stage_tools = [
            item for item in task["expected_tools"] if item["stage"] == stage
        ]
        call_ids = []
        model_calls = []
        for index, item in enumerate(stage_tools, start=1):
            call_id = f"stage{stage}_call{index}"
            call_ids.append(call_id)
            model_calls.append({
                "id": call_id,
                "type": "function",
                "function": {
                    "name": item["tool"],
                    "arguments": json.dumps(item["arguments"], ensure_ascii=False),
                },
            })

        messages.append({"role": "assistant", "tool_calls": model_calls})
        for call_id, item in zip(call_ids, stage_tools):
            messages.append({
                "role": "tool",
                "tool_call_id": call_id,
                "content": expected_tool_result(item),
            })

    return len(json.dumps({"messages": messages}, ensure_ascii=False))


def save_task(task):
    with open("long_task.json", "w", encoding="utf-8") as file:
        json.dump(task, file, ensure_ascii=False, indent=2)
        file.write("\n")


if __name__ == "__main__":
    task = build_task()
    save_task(task)
    context_chars = estimate_context_chars(task)
    print(f"Generated long_task.json with {task['expected_tool_calls']} expected calls.")
    print(f"Exercise counts: {task['exercise_counts']}")
    print(f"Task text: {len(task['task'])} characters.")
    print(
        "Estimated final request payload lower bound (system, task, staged "
        f"tool calls/results; excluding tool schemas): {context_chars} characters."
    )
    print(
        "Approximate token range (1 token ≈ 2–4 characters): "
        f"{ceil(context_chars / 4)}–{ceil(context_chars / 2)} tokens."
    )
