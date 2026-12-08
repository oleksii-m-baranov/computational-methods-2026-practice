"""Перевірка середовища без показу ключів та без запуску 90 дослідів."""
import importlib.metadata
import json
import os
import sys
import urllib.request
from pathlib import Path
import config

os.chdir(config.ROOT)
problems=[]
print('Python:',sys.version.split()[0])
for package in ['openai','pydantic','python-dotenv','langfuse','numpy','faiss-cpu']:
    try: print(package,importlib.metadata.version(package))
    except importlib.metadata.PackageNotFoundError: problems.append('Не встановлено '+package)
print('Модель чату:',config.MODEL,'; вікно:',config.NUM_CTX)
print('Модель ембедингів:',config.EMBED_MODEL)
url=config.BASE_URL.removesuffix('/v1')
try:
    for model in [config.MODEL,config.EMBED_MODEL]:
        request=urllib.request.Request(url+'/api/show',data=json.dumps({'model':model}).encode(),headers={'Content-Type':'application/json'})
        with urllib.request.urlopen(request,timeout=15) as response: info=json.load(response)
        print(model,': доступна')
        if model==config.MODEL:
            params=info.get('parameters','')
            if not any(line.split()==['num_ctx','4096'] for line in params.splitlines()): problems.append('num_ctx моделі не дорівнює 4096')
            if not any(line.split()==['repeat_penalty','1.1'] for line in params.splitlines()): problems.append('repeat_penalty моделі не дорівнює 1.1')
except Exception:
    problems.append('Ollama недоступний або потрібну модель не знайдено. Перевірте ollama list.')
keys=['LANGFUSE_PUBLIC_KEY','LANGFUSE_SECRET_KEY']
if not all(os.getenv(k) for k in keys):
    problems.append('Не знайдено налаштування Langfuse. Скопіюйте свій .env у lab5.')
else:
    try:
        from langfuse import get_client
        if get_client().auth_check(): print('Langfuse: підключення успішне; ключі приховані')
        else: problems.append('Langfuse: перевірка доступу не пройдена')
    except Exception:
        problems.append('Langfuse недоступний. Перевірте адресу та ключі локально, не надсилайте їх у чат.')
if problems:
    print('\n'.join('ПОМИЛКА: '+x for x in problems));sys.exit(1)
print('PREFLIGHT OK')
