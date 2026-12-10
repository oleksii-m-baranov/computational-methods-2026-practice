from dotenv import load_dotenv

load_dotenv()

BASE_URL = "http://localhost:11434/v1"
API_KEY = "ollama"
MODEL = "qwen3:4b"
MAX_STEPS = 8
TEMPERATURE = 0
SYSTEM = """Ти консультант будівельного магазину. Допомагаєш розрахувати матеріали для ремонту.
Не вигадуй дані — усе, чого не знаєш, дізнавайся інструментом.
Не рахуй самостійно, для цього є окремий інструмент.
Якщо потрібного інструмента немає, чесно скажи про це.
Коли даних достатньо, дай коротку відповідь українською."""

LAB_LOGFILE_NAME = "lab3"
MAX_RETRIES = 2
ALLOWED = ["search_works", "material_info", "calc_materials"]
RUN_TAG = "checks"
