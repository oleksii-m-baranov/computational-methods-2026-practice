"""Архів для перевірки результатів; ключі, кеші та середовища не включаються."""
from datetime import datetime
from pathlib import Path
import zipfile
root=Path(__file__).resolve().parent
path=root.parent/('Lab5_Mahdych_Review_'+datetime.now().strftime('%Y%m%d_%H%M%S')+'.zip')
excluded={'venv','.venv','__pycache__','cache','state','chroma_db','chroma_cos','chroma_default','.git'}
with zipfile.ZipFile(path,'w',zipfile.ZIP_DEFLATED) as z:
    for p in sorted(root.rglob('*')):
        rel=p.relative_to(root)
        if not p.is_file() or any(x in excluded for x in rel.parts): continue
        if p.name.startswith('.env') or p.name.startswith('embeddings_cache') or p.suffix in {'.pyc','.zip'}: continue
        z.write(p,'lab5/'+rel.as_posix())
print('Архів для перевірки:',path)
