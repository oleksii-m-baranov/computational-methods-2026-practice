"""Перевірки без Ollama і без мережевих трас. Синтетичні вектори — лише тест коду."""
import os
os.environ['LANGFUSE_TRACING_ENABLED']='false'
os.environ.setdefault('LANGFUSE_PUBLIC_KEY','pk-lf-offline-test')
os.environ.setdefault('LANGFUSE_SECRET_KEY','sk-lf-offline-test')
import hashlib
import json
from pathlib import Path
import re
import tempfile
import config
os.chdir(config.ROOT)
import chunking
import rag
import schemas
import tools
import dispatcher
from arguments import DocsArgs
from checks import check_meaning
from evaluation import contains_value

for rel, sha in json.loads(Path('reference/source_hashes.json').read_text()).items():
    assert hashlib.sha256(Path(rel).read_bytes()).hexdigest()==sha, rel

assert config.NUM_CTX==4096 and config.TEMPERATURE==0
assert config.COMPRESS=='none' and not config.USE_STATE and not config.USE_CACHE
assert config.ALLOWED==['search_docs','product_info','scale_amount']
assert schemas.RAG_DESCRIPTIONS['A']==schemas.DESCRIPTIONS['search_recipes']
assert len({c['function']['name'] for c in schemas.SCHEMAS})==3
assert tools.scale_amount(300,4,10)=='750.0'
assert check_meaning('search_docs',DocsArgs(query='тест')) is None
assert dispatcher.call_tool('search_docs','{"query":"а"}')[0]=='schema'
assert dispatcher.call_tool('search_docs','{"query":"тест","other":1}')[0]=='schema'
assert dispatcher.call_tool('search_recipes','{"query":"рис"}')[0]=='permission'
assert dispatcher.call_tool('scale_amount','{"amount":300,"base_servings":4,"target_servings":0}')[0]=='schema'

files=sorted(Path('data/docs').glob('*.txt'));assert len(files)==5
seen=set()
for p in files:
    text=p.read_text(encoding='utf-8').strip();parts=text.split('\n\n')
    assert 3000<=len(text)<=4000,(p,len(text))
    assert 7<=len(parts)-1<=9
    for para in parts[1:]:
        count=len(re.findall(r'[.!?](?:\s|$)',para))
        assert 2<=count<=4,(p,count)
    numbers=set(re.findall(r'\b\d+(?:\.\d+)?\b',text))
    assert len(numbers)>=6
    assert not numbers & seen,(p,numbers & seen)
    seen|=numbers

cases=json.loads(Path('rag_cases.json').read_text(encoding='utf-8'))
whole=' '.join(re.sub(r'\s+',' ',d['text']) for d in chunking.load_documents(config.DOC_DIRS))
for c in cases:
    if c['kind']=='none': continue
    assert 3<=len(c['must_contain'].split())<=6
    assert whole.count(c['must_contain'])==1,c['id']
    assert len(re.findall(r'(?<!\d)'+re.escape(c['expected'])+r'(?!\d)',whole))==1,c['id']
assert contains_value('Разом 13,5 грн','13.5')
assert not contains_value('143 хвилини','43')
assert not contains_value('43.5 хвилини','43')

# Незалежні від моделі тести FAISS: нормалізація, -1, поріг, метадані.
original=rag.embedder.embed
try:
    rag.embedder.embed=lambda texts:[[1.,0.] for _ in texts]
    idx=rag.Index([dict(source='test.txt',chunk=0,text='Контрольний фрагмент')],[[2.,0.]],rag.settings())
    assert len(idx.search('контроль',5))==1
    assert abs(idx.search('контроль',1)[0]['score']-1)<1e-6
    with tempfile.TemporaryDirectory() as d:
        idx.save(d);loaded=rag.Index.load(d);assert len(loaded.chunks)==1
        meta=Path(d)/'meta.json';bad=json.loads(meta.read_text());bad['size']+=1;meta.write_text(json.dumps(bad))
        try: rag.Index.load(d)
        except RuntimeError: pass
        else: raise AssertionError('Не відхилено несумісний індекс')
    rag.set_index(idx)
    old_score=config.MIN_SCORE;config.MIN_SCORE=1.1
    assert tools.search_docs('контроль')=='У документах нічого схожого не знайдено.'
    config.MIN_SCORE=0.0
    assert '[1] Джерело: test.txt' in tools.search_docs('контроль')
    config.MIN_SCORE=old_score
finally:
    rag.embedder.embed=original;rag.set_index(None);rag.TRACE.clear()
print('SELF CHECK OK: дані, схеми, диспетчер, метрики, FAISS, поріг, метадані.')
print('Це перевірка коду. Якість RAG і швидкість Ollama тут не вимірювалися.')
