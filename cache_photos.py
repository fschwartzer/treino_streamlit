"""Opcional: baixa fotos em uma máquina com acesso à internet."""
from urllib.request import urlopen, Request
from urllib.parse import quote
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
from plan import PLAN, CARDIO
BASE='https://raw.githubusercontent.com/yuhonas/free-exercise-db/main/exercises/'
ROOT=Path(__file__).parent/'assets'/'photos'
refs=set()
for e in [e for p in PLAN.values() for e in p['exercises']]+[CARDIO]:
    for r in (e['image'] if isinstance(e['image'],list) else [e['image']]):
        if not r.startswith('local:'): refs.add(r)

def fetch(job):
    ref,i=job; p=ROOT/ref/f'{i}.jpg'
    if p.exists():return True
    try:
        with urlopen(Request(BASE+quote(ref,safe='')+f'/{i}.jpg',headers={'User-Agent':'treino-pessoal/1.0'}),timeout=30) as f: data=f.read()
        if not data.startswith(b'\xff\xd8'): raise ValueError('Resposta não é JPEG')
        p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data);return True
    except Exception as e: print(f'{ref}/{i}: {e}');return False
if __name__=='__main__':
    jobs=[(r,i) for r in sorted(refs) for i in range(2)]
    with ThreadPoolExecutor(max_workers=4) as pool: count=sum(pool.map(fetch,jobs))
    print(f'{count}/{len(jobs)} fotos disponíveis localmente.')
