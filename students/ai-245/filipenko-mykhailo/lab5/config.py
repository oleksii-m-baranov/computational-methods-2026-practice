from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://localhost:11434/v1"
API_KEY = "ollama"

MODEL = "qwen25-rag"

MAX_STEPS = 8
MAX_STEPS_LONG = 25

NUM_CTX = 4096
TEMPERATURE = 0

SYSTEM = """Ти консультант магазину ноутбуків. Відповідай українською мовою.

Правила роботи:
1. Якщо користувач просить підібрати ноутбук, виклич search_docs.
2. Якщо користувач запитує ціну, наявність або гарантію, спочатку знайди модель через search_docs, а потім обов'язково виклич laptop_info.
3. Якщо користувач просить розрахувати розстрочку, послідовно виклич search_docs, laptop_info та calc_installment.
4. Для search_docs передавай аргумент query тільки як текстовий рядок, не список.
5. Якщо пошук не знайшов відповідних ноутбуків, чесно повідом про це. Не пропонуй моделі, яких немає в результатах пошуку.
6. Якщо користувач просить зарезервувати ноутбук, повідом, що резервування недоступне, оскільки такого інструмента немає.
7. Не вигадуй характеристики, ціни та наявність ноутбуків.
8. Не завершуй відповідь, доки не виконаєш усі необхідні виклики інструментів.
9. Для розстрочки використовуй тільки результат calc_installment, не обчислюй платіж самостійно.
10. Не стверджуй, що виконаєш дію пізніше. Виконай потрібні виклики зараз.

Коли отримаєш усі необхідні дані, дай коротку та зрозумілу відповідь українською мовою."""

MAX_RETRIES = 2

ALLOWED = [
    "search_docs",
    "laptop_info",
    "calc_installment"
]

RUN_TAG = "ctx-control"
LAB_LOGFILE_NAME = "lab5"

COMPRESS = "none"
COMPRESS_AT = 2150
KEEP_LAST = 6

USE_STATE = False
STATE_RESULT_CHARS = 200

USE_CACHE = False

# Налаштування RAG
EMBED_MODEL = "bge-m3"

DOC_DIRS = [
    "data/corpus",
    "data/docs"
]

INDEX_DIR = "index"

# Чанкінг
CHUNK_METHOD = "paragraphs"
CHUNK_SIZE = 800
CHUNK_OVERLAP = 0
WITH_TITLE = False

# Пошук
TOP_K = 3
MIN_SCORE = 0.5659

DOCS_DESCRIPTION = "B"