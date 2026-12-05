"""Зберігає вивід скрипта і показує його на екрані.
python capture.py embed_check.py
python capture.py show_chunks.py data/docs/d01.txt fixed 200 0
"""
import datetime
import os
from pathlib import Path
import re
import subprocess
import sys
root=Path(__file__).resolve().parent
os.chdir(root)
if len(sys.argv)<2: raise SystemExit('Вкажіть скрипт і його аргументи')
script=Path(sys.argv[1])
if script.name!=str(script) or script.suffix!='.py': raise SystemExit('Вкажіть ім’я .py з поточної папки')
Path('logs').mkdir(exist_ok=True)
tag=re.sub(r'[^a-zA-Z0-9_-]+','_', '_'.join(sys.argv[1:]))
path=Path('logs')/(tag+'_'+datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.log')
env=dict(os.environ,PYTHONUTF8='1',PYTHONIOENCODING='utf-8')
with path.open('w',encoding='utf-8') as out:
    process=subprocess.Popen([sys.executable,'-u',*sys.argv[1:]],stdout=subprocess.PIPE,stderr=subprocess.STDOUT,text=True,encoding='utf-8',env=env)
    try:
        for line in process.stdout:
            print(line,end='',flush=True);out.write(line);out.flush()
        code=process.wait()
    except KeyboardInterrupt:
        process.terminate();process.wait();raise
print('Лог:',path)
sys.exit(code)
