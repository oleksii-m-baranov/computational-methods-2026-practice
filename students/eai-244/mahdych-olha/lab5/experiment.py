"""Збереження прогресу та окремий процес для кожного запуску."""
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent

def atomic_json(path, data):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    tmp = path.with_suffix(path.suffix + '.tmp')
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding='utf-8')
    tmp.replace(path)


def fingerprint():
    paths = list(ROOT.glob('*.py')) + list((ROOT/'data').rglob('*')) + [ROOT/'rag_cases.json', ROOT/'tasks.json']
    result = {}
    for p in sorted(paths):
        if p.is_file():
            result[p.relative_to(ROOT).as_posix()] = hashlib.sha256(p.read_bytes()).hexdigest()
    return result


def lock_series(folder):
    folder = Path(folder)
    path = folder/'manifest.json'
    current = fingerprint()
    if path.exists():
        old = json.loads(path.read_text(encoding='utf-8'))
        if old['files'] != current:
            raise SystemExit('STOP: дані або код змінилися після початку серії. Не змішуйте різні умови. Збережіть поточні результати окремо та обговоріть новий запуск.')
    else:
        import config
        atomic_json(path, {'files': current, 'model': config.MODEL, 'num_ctx': config.NUM_CTX,
                          'temperature': config.TEMPERATURE, 'created': time.strftime('%Y-%m-%d %H:%M:%S')})


def run_case(mode, name, case, logfile, result_path):
    """Процес обмежений у часі; завершені результати ніколи не перезаписуються."""
    import config
    path = Path(result_path)
    if path.exists():
        return json.loads(path.read_text(encoding='utf-8'))
    request = path.with_suffix('.request.json')
    atomic_json(request, dict(mode=mode, name=name, case=case, logfile=logfile, output=str(path)))
    start = time.monotonic()
    cmd = [sys.executable, '-u', str(ROOT/'run_case.py'), str(request)]
    env = dict(os.environ, PYTHONUTF8='1', PYTHONIOENCODING='utf-8')
    process = subprocess.Popen(cmd, cwd=ROOT, env=env)
    status = None
    try:
        code = process.wait(timeout=config.RUN_TIMEOUT)
        if code != 0 or not path.exists():
            status = 'worker_error'
    except subprocess.TimeoutExpired:
        process.kill()
        process.wait()
        status = 'timeout'
    except KeyboardInterrupt:
        process.kill()
        process.wait()
        print('Перервано. Завершені питання збережені; незавершене буде повторено.')
        raise
    finally:
        request.unlink(missing_ok=True)
    if status:
        atomic_json(path, {'answer': None, 'trace': [], 'status': status, 'steps': 0,
                          'prompt_tokens': 0, 'completion_tokens': 0,
                          'seconds': round(time.monotonic()-start, 1),
                          'metrics_complete': False})
        with open(ROOT/'logs'/f'{logfile}.log', 'a', encoding='utf-8') as f:
            f.write(f'\nЗОВНІШНЯ ЗУПИНКА: {status}; підсумкові токени невідомі, див. частковий лог.\n')
    return json.loads(path.read_text(encoding='utf-8'))
