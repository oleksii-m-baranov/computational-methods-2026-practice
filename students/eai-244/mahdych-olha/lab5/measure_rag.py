"""Три описи × три повтори × десять питань, зі збереженням кожного результату.
python measure_rag.py B 1 --trial   пробна серія в окремій папці
python measure_rag.py              основні 90 запусків; повторна команда продовжує серію
"""
import argparse
import csv
import json
import os
from pathlib import Path
from experiment import ROOT, lock_series, run_case
from evaluation import norm, contains_value, admits_unknown, classify

os.chdir(ROOT)
p = argparse.ArgumentParser()
p.add_argument('description', nargs='?', choices=['A','B','C'])
p.add_argument('repeats', nargs='?', default=3, type=int, choices=[1,2,3])
p.add_argument('--trial', action='store_true')
a = p.parse_args()
names = [a.description] if a.description else ['A','B','C']
folder = Path('results/trial' if a.trial else 'results/main')
lock_series(folder)
cases = json.loads(Path('rag_cases.json').read_text(encoding='utf-8'))
fields = ['config','repeat','id','kind','searches','hit','correct','category','top_score','answer',
          'status','steps','prompt_tokens','completion_tokens','seconds','metrics_complete']

def write_csv():
    rows=[]
    for name in ['A','B','C']:
        for repeat in range(1,4):
            for case in cases:
                path=folder/f'{name}-r{repeat}-{case["id"]}.json'
                if not path.exists(): continue
                result=json.loads(path.read_text(encoding='utf-8'))
                searches=len(result['trace'])
                hit=case['kind']!='none' and any(norm(case['must_contain']) in norm(r['text'])
                     for t in result['trace'] for r in t['results'])
                correct=admits_unknown(result['answer']) if case['kind']=='none' else contains_value(result['answer'],case['expected'])
                score=result['trace'][0]['top_score'] if searches else None
                row=dict(config=name,repeat=repeat,id=case['id'],kind=case['kind'],searches=searches,
                         hit=int(hit),correct=int(correct),category=classify(case,searches,hit,correct),
                         top_score=round(score,3) if score is not None else '',answer=result['answer'] or '')
                for key in fields[10:]: row[key]=result[key]
                rows.append(row)
    path=folder/'rag.csv' if a.trial else Path('results/rag.csv')
    tmp=path.with_suffix('.tmp')
    with tmp.open('w',encoding='utf-8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=fields);writer.writeheader();writer.writerows(rows)
    tmp.replace(path)
    print(f'Збережено {len(rows)} рядків у {path}',flush=True)

for repeat in range(1,a.repeats+1):
    for name in names:
        for case in cases:
            runid=f'{name}-r{repeat}-{case["id"]}'
            logfile=f'{"trial_" if a.trial else ""}rag_{name}-r{repeat}'
            print(f'\n=== {runid} ===',flush=True)
            # worker uses the first letter as the description and a complete repeat tag as trace name.
            result=run_case('rag',name,case,logfile,folder/f'{runid}.json')
            write_csv()
            if result['status'] in ('server_error','timeout','worker_error'):
                raise SystemExit('STOP: технічна помилка збережена. Надішліть лог; не видаляйте невдалу спробу.')
print('Готово. Для основної серії: python rag_report.py. Перевірте вручну всі none і correct=0.')
