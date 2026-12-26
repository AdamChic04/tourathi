"""Builds every AR model again, a few at a time. Usage: python -X utf8 tools/ar/build_all.py [monument ids]"""
import json
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

HERE = Path(__file__).resolve().parent
NAMES = {'petra-great-temple': 'great_temple', 'petra-treasury': None, 'amman-temple-of-hercules': 'amman_hercules', 'jerash-nymphaeum': 'jerash_nymphaeum'}


def one(name):
    script = HERE / f"build_{NAMES.get(name, name.replace('-', '_'))}.py"
    start = time.time()
    run = subprocess.run([sys.executable, '-X', 'utf8', str(script)], capture_output=True, text=True, encoding='utf8')
    print(name, 'ok' if run.returncode == 0 else 'FAILED', f'{time.time() - start:.0f}s', run.stdout.strip().replace('\n', ' | ')[-260:], run.stderr.strip()[-400:], flush=True)
    return run.returncode


if __name__ == '__main__':
    ids = sys.argv[1:] or [e['id'] for e in json.loads((HERE.parents[1] / 'assets/ar/catalog.json').read_text(encoding='utf8'))['experiences']]
    with ThreadPoolExecutor(3) as pool:
        bad = sum(pool.map(one, [i for i in ids if NAMES.get(i, '') is not None]))
    sys.exit(bad > 0)
