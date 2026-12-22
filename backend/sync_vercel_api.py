"""Sync the symbolic core into web/api/_core for the Vercel Python function.
Source of truth stays at repo root (engine/, kb/, app/pipeline.py, backend/main.py)."""
import shutil
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
DEST=ROOT/'web'/'api'/'_core'
if DEST.exists(): shutil.rmtree(DEST)
for pkg in ('engine','kb'):
    shutil.copytree(ROOT/pkg, DEST/pkg, ignore=shutil.ignore_patterns('__pycache__'))
(DEST/'app').mkdir(parents=True)
(DEST/'app'/'__init__.py').write_text('')
shutil.copy(ROOT/'app'/'pipeline.py', DEST/'app'/'pipeline.py')
main=(ROOT/'backend'/'main.py').read_text()
main=main.replace('PROJECT_ROOT = Path(__file__).resolve().parent.parent','PROJECT_ROOT = Path(__file__).resolve().parent')
(DEST/'main.py').write_text(main)
print('synced to', DEST)
