"""Явно записує вибрані за таблицями параметри. Не обирає їх замість студента.
python set_retrieval.py paragraphs 800 0 false 0.0
Не копіюйте приклад як остаточні значення: використайте свої вимірювання.
"""
import argparse
from pathlib import Path
import re
p=argparse.ArgumentParser()
p.add_argument('method',choices=['fixed','paragraphs']);p.add_argument('size',type=int)
p.add_argument('overlap',type=int);p.add_argument('title',choices=['true','false']);p.add_argument('score',type=float)
a=p.parse_args()
if a.size<=0 or not 0<=a.overlap<a.size or not -1<=a.score<=1: p.error('Некоректні параметри')
if Path('results/main/manifest.json').exists(): raise SystemExit('Основна серія вже почалася. Параметри змінювати не можна.')
path=Path('config.py');text=path.read_text(encoding='utf-8')
for key,value in dict(CHUNK_METHOD=a.method,CHUNK_SIZE=a.size,CHUNK_OVERLAP=a.overlap,WITH_TITLE=a.title=='true',MIN_SCORE=a.score).items():
    text,n=re.subn(r'^'+key+r' = .*$',key+' = '+repr(value),text,flags=re.M)
    if n!=1: raise SystemExit('Не знайдено однозначний параметр '+key)
path.write_text(text,encoding='utf-8')
print('Параметри записано. Перебудуйте індекс: python build_index.py')
