"""Одне питання з rag_cases.json агентові.

Запуск: python ask.py direct_01
"""

import json
import sys

import agent


def main():
    with open("rag_cases.json", encoding="utf-8") as f:
        cases = {c["id"]: c for c in json.load(f)}

    if len(sys.argv) != 2 or sys.argv[1] not in cases:
        print("Запуск: python ask.py <id>")
        print("Доступні ID:", ", ".join(cases))
        sys.exit(1)

    case = cases[sys.argv[1]]

    answer = agent.run_agent(case["question"])

    print("\nВІДПОВІДЬ:", answer)

    from langfuse import get_client

    get_client().flush()


if __name__ == "__main__":
    main()