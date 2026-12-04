"""Прогоняє всі кроки лаби 5 підряд і збирає результати в send_me.zip.

Запуск з папки lab5 (venv активований, Ollama запущений):
    python run_all.py                  усе, включно з довгим measure_rag.py
    python run_all.py --skip-measure   без measure_rag.py (його ви запускаєте окремо)

Скрипт нічого не вигадує: лише запускає ваші скрипти й зберігає їхній вивід у outputs/.
Для базового прогону lab4 тимчасово міняє ALLOWED у config.py і потім повертає як було.
"""
import os
import re
import shutil
import subprocess
import sys
import time

SKIP_MEASURE = "--skip-measure" in sys.argv
ENV = dict(os.environ, PYTHONIOENCODING="utf-8", PYTHONUTF8="1")
os.makedirs("outputs", exist_ok=True)
os.makedirs("logs", exist_ok=True)
os.makedirs("results", exist_ok=True)

counter = 0


def run(name, *args):
    """Запускає python-скрипт, пише вивід у outputs/NN_name.txt."""
    global counter
    counter += 1
    out_path = os.path.join("outputs", f"{counter:02d}_{name}.txt")
    cmd = [sys.executable, *args]
    print(f"[{counter:02d}] {' '.join(args)} ...", flush=True)
    started = time.time()
    proc = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace", env=ENV)
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(f"$ python {' '.join(args)}\n(код завершення {proc.returncode}, {time.time() - started:.0f} с)\n\n")
        f.write(proc.stdout)
        if proc.stderr:
            f.write("\n--- stderr ---\n")
            f.write(proc.stderr)
    status = "OK" if proc.returncode == 0 else f"ПОМИЛКА (код {proc.returncode}), дивіться {out_path}"
    print(f"     {status}", flush=True)
    return proc.returncode


def remove(path):
    if os.path.exists(path):
        os.remove(path)


def set_allowed(value_line):
    """Замінює рядок ALLOWED = ... у config.py. Повертає старий текст файла."""
    with open("config.py", encoding="utf-8") as f:
        old = f.read()
    new, n = re.subn(r"^ALLOWED\s*=.*$", value_line, old, count=1, flags=re.M)
    if n != 1:
        raise SystemExit("Не знайшов рядок ALLOWED у config.py")
    with open("config.py", "w", encoding="utf-8", newline="") as f:
        f.write(new)
    return old


# --- 1. перевірки й пошук без агента -----------------------------------------
run("check_cases", "check_cases.py")
run("embed_check", "embed_check.py")
run("show_chunks_fixed200_0", "show_chunks.py", "data/docs/d01.txt", "fixed", "200", "0")
run("show_chunks_fixed500_100", "show_chunks.py", "data/docs/d01.txt", "fixed", "500", "100")
run("show_chunks_paragraphs800", "show_chunks.py", "data/docs/d01.txt", "paragraphs", "800")
run("check_retrieval", "check_retrieval.py")
run("build_index", "build_index.py")                    # індекс під параметри з config.py
run("check_retrieval_scores", "check_retrieval.py", "scores")
run("try_tool_D1", "try_tool.py", "D1")
run("try_tool_N1", "try_tool.py", "N1")
run("ask_D1", "ask.py", "D1")

# --- 2. вимірювання агента ----------------------------------------------------
if SKIP_MEASURE:
    print("measure_rag.py пропущено (--skip-measure)")
else:
    run("measure_rag", "measure_rag.py")
if os.path.exists("results/rag.csv"):
    run("rag_report", "rag_report.py")
else:
    print("results/rag.csv немає: спершу запустіть python measure_rag.py, потім python run_all.py --skip-measure")

# --- 3. звичайні задачі: lab4 (до) і lab5 (після) ---------------------------------
original_config = None
try:
    original_config = set_allowed('ALLOWED = ["search_recipes", "product_info", "scale_amount"]')
    remove("logs/lab5.log")
    run("agent_runner_lab4_baseline", "agent_runner.py")
    if os.path.exists("logs/lab5.log"):
        shutil.move("logs/lab5.log", "logs/run_lab4.log")
finally:
    if original_config is not None:
        with open("config.py", "w", encoding="utf-8", newline="") as f:
            f.write(original_config)             # повертаємо ALLOWED як було

remove("logs/lab5.log")
run("agent_runner_rag", "agent_runner.py")
if os.path.exists("logs/lab5.log"):
    shutil.move("logs/lab5.log", "logs/run_rag.log")

# --- 4. пакуємо те, що треба надіслати -----------------------------------------------
staging = "send_me"
shutil.rmtree(staging, ignore_errors=True)
os.makedirs(staging)
for item in ["outputs", "logs", "results", "state", "data", "index/meta.json", "config.py", "rag_cases.json", "tasks.json"]:
    if os.path.isdir(item):
        shutil.copytree(item, os.path.join(staging, item))
    elif os.path.exists(item):
        dest = os.path.join(staging, os.path.dirname(item))
        os.makedirs(dest, exist_ok=True)
        shutil.copy(item, dest)
shutil.make_archive("send_me", "zip", staging)
shutil.rmtree(staging)
print("\nГотово. Надішліть файл send_me.zip.")
