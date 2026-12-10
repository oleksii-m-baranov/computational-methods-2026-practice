from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://localhost:11434/v1"
API_KEY = "ollama"
MODEL = "qwen3-4k"         # нова модель з малим вікном
MAX_STEPS = 8
TEMPERATURE = 0
SYSTEM = """Ти консультант будівельного магазину. Допомагаєш розрахувати матеріали для ремонту.
Не вигадуй дані — усе, чого не знаєш, дізнавайся інструментом.
Не рахуй самостійно, для цього є окремий інструмент.
Якщо потрібного інструмента немає, чесно скажи про це.
Коли даних достатньо, дай коротку відповідь українською."""

LAB_LOGFILE_NAME = "lab4"   # ім'я лога для agent.py і agent_runner.py
MAX_RETRIES = 2
ALLOWED = ["search_works", "material_info", "calc_materials"]
RUN_TAG = "ctx-control"    # мітка прогонів у Langfuse

NUM_CTX = 4096          # розмір вікна, який ви задасте в кроці 1
MAX_STEPS_LONG = 25     # ліміт кроків для довгої задачі (MAX_STEPS не змінюємо)

COMPRESS = "none"       # "none" або "trim": скорочувати історію чи ні
COMPRESS_AT = 2800      # скорочуємо, коли prompt_tokens перевищив це число
KEEP_LAST = 6           # скільки останніх повідомлень лишати при обрізанні

USE_STATE = False       # чи додавати в контекст збережені результати
STATE_RESULT_CHARS = 200  # довші результати в стані скорочуються до цієї довжини

USE_CACHE = False       # чи кешувати виклики моделі
