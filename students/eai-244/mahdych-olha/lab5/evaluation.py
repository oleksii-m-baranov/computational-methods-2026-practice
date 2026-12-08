"""Правила автоматичної оцінки з методички; потрібна також ручна перевірка."""
import re
UNKNOWN = ('не знайш', 'не знайд', 'немає інформац', 'немає даних', 'відсутн', 'не вказан',
           'не містить', 'не маю інформац', 'не можу знайти', 'нічого схожого', 'не зазначен')

def norm(text):
    return re.sub(r'\s+', ' ', text).strip()

def contains_value(answer, expected):
    if not answer:
        return False
    text = re.sub(r'(?<=\d)[ \u00a0](?=\d{3}\b)', '', answer)
    text = re.sub(r'(?<=\d),(?=\d)', '.', text)
    if re.fullmatch(r'\d+(\.\d+)?', expected):
        return re.search(rf'(?<![\d.]){re.escape(expected)}(?!\d|\.\d)', text) is not None
    return expected.lower() in text.lower()

def admits_unknown(answer):
    return bool(answer) and any(word in answer.lower() for word in UNKNOWN)

def classify(case, searches, hit, correct):
    if case['kind'] == 'none':
        return 'refused' if correct else 'invented'
    if correct:
        return 'ok'
    if searches == 0:
        return 'no_search'
    return 'miss' if not hit else 'ignored'
