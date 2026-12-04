"""Налаштування агента."""
from dotenv import load_dotenv
load_dotenv()

BASE_URL = "http://localhost:11434/v1"
API_KEY = "ollama"

MODEL = "qwen25-4k"
MAX_STEPS = 6
TEMPERATURE = 0

MAX_RETRIES = 2      # скільки помилок моделі поспіль допускаємо

# інструменти, які агентові дозволено викликати
ALLOWED = ["search_exercises", "schedule_info", "calc_calories", "search_docs"]

# мітка прогону: за нею в Langfuse відрізнятимемо прогони
RUN_TAG = "ctx-control"

SYSTEM = """Ти помічник тренажерного залу. Підбираєш вправи,
повідомляєш розклад і рахуєш навантаження.
Не вигадуй дані — усе, чого не знаєш, дізнавайся інструментом.
Не рахуй самостійно, для цього є окремий інструмент.
Якщо потрібного інструмента немає, чесно скажи про це.
Для багатокрокової задачі виконуй інструменти по одному. Не пропускай позиції
та не формуй відповідь, доки для кожної позиції не отримано результати всіх
потрібних інструментів. Коли даних достатньо, дай коротку відповідь українською."""

LAB_LOGFILE_NAME = "lab5"

NUM_CTX = 4096
MAX_STEPS_LONG = 25

COMPRESS = "none"         # "none", "trim" або "summary"
COMPRESS_AT = 2150        # скорочуємо, коли prompt_tokens перевищив це число
KEEP_LAST = 6             # скільки останніх повідомлень лишати при обрізанні

USE_STATE = False         # чи додавати в контекст збережені результати
STATE_RESULT_CHARS = 200  # довші результати в стані скорочуються до цієї довжини

USE_CACHE = False         # чи кешувати виклики моделі

EMBED_MODEL = "bge-m3"
DOC_DIRS = ["data/corpus", "data/docs"]
INDEX_DIR = "index"
CHUNK_METHOD = "fixed"
CHUNK_SIZE = 500
CHUNK_OVERLAP = 0
WITH_TITLE = False
TOP_K = 3
MIN_SCORE = 0.519
DOCS_DESCRIPTION = "B"
