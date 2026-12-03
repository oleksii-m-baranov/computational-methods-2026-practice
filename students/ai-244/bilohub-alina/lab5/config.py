from dotenv import load_dotenv

load_dotenv()

LAB_LOGFILE_NAME = "lab5"   # ім'я лога: logs/lab5.log

BASE_URL = "http://localhost:11434/v1"
API_KEY = "ollama"

MODEL = "qwen25-4k"      # модель з вікном 4096 (з лабораторної № 4)
MAX_STEPS = 6
TEMPERATURE = 0

SYSTEM = """Ти помічник бібліотеки. Допомагаєш читачам знайти книжку
та дізнатися умови видачі.
Не вигадуй дані – усе, чого не знаєш, дізнавайся інструментом.
Не рахуй самостійно, для цього є окремий інструмент.
Якщо потрібного інструмента немає, чесно скажи про це.
Коли даних достатньо, дай коротку відповідь українською."""

MAX_RETRIES = 2      # скільки помилок моделі поспіль допускаємо

# інструменти, які агентові дозволено викликати, варіант 1
ALLOWED = ["search_docs", "book_info", "calculate"]

# мітка прогону: за нею в Langfuse відрізнятимемо прогони
RUN_TAG = "ctx-control"   # мітка прогонів у Langfuse

NUM_CTX = 4096          # розмір вікна не змінюється
MAX_STEPS_LONG = 25     # ліміт кроків для довгої задачі (MAX_STEPS не змінюємо)

COMPRESS = "none"           # скорочення історії вимкнено (лабораторна № 4)
COMPRESS_AT = 1200      # скорочуємо, коли prompt_tokens перевищив це число
KEEP_LAST = 6           # скільки останніх повідомлень лишати при обрізанні

USE_STATE = False
STATE_RESULT_CHARS = 200  # довші результати в стані скорочуються до цієї довжини

USE_CACHE = False

ONE_CALL_PER_STEP = True   # виконувати лише перший із викликів, запрошених моделлю за один крок

EMBED_MODEL = "bge-m3"                   # модель ембедингів
DOC_DIRS = ["data/corpus", "data/docs"]  # де лежать документи
INDEX_DIR = "index"                      # куди зберігається індекс
CHUNK_METHOD = "fixed"
CHUNK_SIZE = 200
CHUNK_OVERLAP = 0
WITH_TITLE = False
TOP_K = 3                                # скільки чанків повертає пошук
MIN_SCORE = 0.60
DOCS_DESCRIPTION = "B"                   # який опис search_docs використовувати: "A", "B" або "C"
