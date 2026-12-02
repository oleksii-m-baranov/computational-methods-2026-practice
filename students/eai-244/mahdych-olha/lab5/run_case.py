"""Внутрішній запуск одного питання. Викликається скриптами вимірювання."""
import json
import sys
from pathlib import Path
import config
from experiment import atomic_json

request = json.loads(Path(sys.argv[1]).read_text(encoding='utf-8'))
if request['mode'] == 'baseline':
    config.ALLOWED = ['search_recipes', 'product_info', 'scale_amount']
import schemas
if request['mode'] != 'baseline':
    schemas.set_description('search_docs', schemas.RAG_DESCRIPTIONS[request['name']])
import agent
import rag
from langfuse import get_client, propagate_attributes
from utils.lab_logger import custom_logger

case = request['case']
logger = custom_logger(request['logfile'])
run_id = Path(request['output']).stem
trial = 'trial' in Path(request['output']).parts
if trial:
    run_id = 'trial-' + run_id
tag = f"rag-{'trial-' if trial else ''}{request['name']}"
if request['mode'] == 'baseline':
    run_id = 'baseline-4k-' + run_id
    tag = 'baseline-4k'
elif 'ordinary_rag' in Path(request['output']).parts:
    run_id = 'ordinary-B-' + run_id
    tag = 'ordinary-B'
logger.info(f"\n##### {run_id}")
rag.TRACE.clear()
try:
    with propagate_attributes(trace_name=f"rag-{run_id}",
                              tags=[tag]):
        answer = agent.run_agent(case['question'], logfile_name=request['logfile'],
                                 task_id=f"{request['name']}-{case['id']}", log_overwrite=False)
    atomic_json(request['output'], dict(answer=answer, trace=list(rag.TRACE),
                                      metrics_complete=True, **agent.LAST_RUN))
finally:
    get_client().flush()
