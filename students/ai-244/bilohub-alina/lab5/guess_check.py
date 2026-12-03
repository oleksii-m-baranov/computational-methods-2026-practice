"""Перевірка, що відповіді не можна вгадати: три питання моделі напряму, без документів.
Запуск: python guess_check.py   (те саме, що ollama run <модель> і ввести питання)"""
import json

from openai import OpenAI

import config

client = OpenAI(base_url=config.BASE_URL, api_key=config.API_KEY)
with open("rag_cases.json", encoding="utf-8") as f:
    cases = {c["id"]: c for c in json.load(f)}

for case_id in ("D1", "P1", "P3"):
    case = cases[case_id]
    response = client.chat.completions.create(
        model=config.MODEL, temperature=0,
        messages=[{"role": "user", "content": case["question"]}])
    answer = response.choices[0].message.content.strip().replace("\n", " ")
    guessed = case["expected"] in answer
    print(f"{case_id}: {case['question']}")
    print(f"   відповідь моделі: {answer[:300]}")
    print(f"   очікуване значення: {case['expected']} -> {'ВГАДАЛА (замініть значення в документі)' if guessed else 'не вгадала'}\n")
