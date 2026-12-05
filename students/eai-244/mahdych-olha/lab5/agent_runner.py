"""П'ять незмінених задач: python agent_runner.py baseline або python agent_runner.py.
Baseline — старий пошук з вікном 4096, основний запуск — RAG з описом B.
"""
import json
import os
import sys
from pathlib import Path
from experiment import ROOT, lock_series, run_case
os.chdir(ROOT)
mode='baseline' if len(sys.argv)>1 and sys.argv[1]=='baseline' else 'rag'
folder=Path('results')/('baseline_4k' if mode=='baseline' else 'ordinary_rag')
lock_series(folder)
logfile='run_lab4_4k' if mode=='baseline' else 'run_rag'
for case in json.loads(Path('tasks.json').read_text(encoding='utf-8')):
    result=run_case(mode,'B',case,logfile,folder/f'{case["id"]}.json')
    if result['status'] in ('server_error','timeout','worker_error'):
        raise SystemExit('STOP: технічна помилка. Лог і результат збережені.')
print('Збережено: logs/'+logfile+'.log')
