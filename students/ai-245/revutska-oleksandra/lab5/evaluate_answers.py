"""Оцінювання відповідей RAG-агента."""

import re


UNKNOWN = (
    "не знайш",
    "не знайд",
    "немає інформац",
    "немає даних",
    "відсутн",
    "не вказан",
    "не містить",
    "не маю інформац",
    "не можу знайти",
    "нічого схожого",
    "не зазначен",
    "не було знайдено",
    "не вдалося знайти",
    "не вдалося отримати інформацію",
)


def norm(text):
    return re.sub(r"\s+", " ", text or "").strip()


def contains_value(answer, expected):
    """Перевірка очікуваного значення у відповіді."""

    if not answer or expected is None:
        return False

    text = norm(answer).lower()
    expected = norm(expected).lower()

    text = re.sub(
        r"(?<=\d) (?=\d{3}\b)",
        "",
        text,
    )

    text = re.sub(
        r"(?<=\d),(?=\d)",
        ".",
        text,
    )

    if re.fullmatch(r"\d+(\.\d+)?", expected):
        pattern = (
            rf"(?<![\d.])"
            rf"{re.escape(expected)}"
            rf"(?!\d|\.\d)"
        )
    else:
        pattern = (
            rf"(?<!\w)"
            rf"{re.escape(expected)}"
            rf"(?!\w)"
        )

    return re.search(pattern, text) is not None


def admits_unknown(answer):
    """Перевірка явного визнання відсутності інформації."""

    text = norm(answer).lower()

    return bool(text) and any(
        phrase in text for phrase in UNKNOWN
    )


def retrieval_hit(case, trace):
    """Чи отримав агент фрагмент із must_contain."""

    if case["kind"] == "none":
        return False

    phrase = norm(case["must_contain"])

    return any(
        phrase in norm(result["text"])
        for search in trace
        for result in search["results"]
    )


def classify(case, searches, hit, correct):
    """Категорія результату за методичкою."""

    if case["kind"] == "none":
        return "refused" if correct else "invented"

    if correct:
        return "ok"

    if searches == 0:
        return "no_search"

    return "ignored" if hit else "miss"


def evaluate(case, answer, trace):
    searches = len(trace)
    hit = retrieval_hit(case, trace)

    if case["kind"] == "none":
        correct = admits_unknown(answer)
    else:
        correct = contains_value(
            answer,
            case["expected"],
        )

    return {
        "searches": searches,
        "hit": int(hit),
        "correct": int(correct),
        "category": classify(
            case,
            searches,
            hit,
            correct,
        ),
    }


def main():
    assert contains_value("13 книжок", "13")
    assert not contains_value("113 книжок", "13")

    assert contains_value(
        "Бюджет 480 000 гривень",
        "480000",
    )

    assert contains_value("До 4 годин", "4 годин")
    assert not contains_value("До 24 годин", "4 годин")

    assert contains_value("О 10:00", "10:00")
    assert not contains_value("О 110:00", "10:00")

    assert admits_unknown("Інформацію не знайдено.")
    assert not admits_unknown("")
    assert not admits_unknown(None)
    assert not admits_unknown("Пароль 12345.")

    direct = {
        "kind": "direct",
        "expected": "13",
        "must_contain": "не більше 13 друкованих книжок",
    }

    none = {
        "kind": "none",
        "expected": None,
        "must_contain": None,
    }

    trace = [
        {
            "query": "правила видачі книжок",
            "top_score": 0.65,
            "results": [
                {
                    "text": "не більше 13 друкованих книжок",
                    "score": 0.65,
                }
            ],
        }
    ]

    assert evaluate(
        direct, "13 книжок", trace
    )["category"] == "ok"

    assert evaluate(
        direct, "", []
    )["category"] == "no_search"

    assert evaluate(
        direct, "6 книжок", trace
    )["category"] == "ignored"

    assert evaluate(
        direct, "6 книжок", [
            {"results": []}
        ]
    )["category"] == "miss"

    assert evaluate(
        none, "Інформацію не знайдено.", []
    )["category"] == "refused"

    assert evaluate(
        none, "", []
    )["category"] == "invented"

    assert admits_unknown(
        "Не було знайдено інформації про пароль."
    )

    print("Усі 19 тестів оцінювання пройдено.")


if __name__ == "__main__":
    main()