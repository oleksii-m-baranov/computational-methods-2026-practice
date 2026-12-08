"""Три питання моделі без документів: виклик ollama run, як у кроці 2."""
import json
from pathlib import Path
import subprocess
import config
from experiment import atomic_json
cases=json.loads(Path('rag_cases.json').read_text(encoding='utf-8'))
folder=Path('results/no_docs');folder.mkdir(parents=True,exist_ok=True)
for cid in ['D1','P3','D4']:
    case=next(c for c in cases if c['id']==cid)
    path=folder/(cid+'.json')
    if path.exists():
        old=json.loads(path.read_text(encoding='utf-8'))
        if old['question']!=case['question']: raise SystemExit('Питання змінилося: збережіть стару перевірку окремо.')
        print(cid,old['answer']);continue
    print('ПИТАННЯ:',case['question'],flush=True)
    try:
        result=subprocess.run(['ollama','run',config.MODEL,case['question']],capture_output=True,text=True,
                              encoding='utf-8',errors='replace',timeout=config.RUN_TIMEOUT)
    except subprocess.TimeoutExpired:
        raise SystemExit('STOP: Ollama не відповів у відведений час. Надішліть повідомлення про помилку.')
    if result.returncode: raise SystemExit('STOP: ollama run завершився з помилкою. Перевірте Ollama.')
    answer=result.stdout.strip()
    atomic_json(path,dict(question=case['question'],expected=case['expected'],answer=answer,model=config.MODEL))
    print(answer)
print('Перевірте вручну: чи вгадав агент число? Якщо так, за методичкою змініть факт до першої серії вимірювань.')
