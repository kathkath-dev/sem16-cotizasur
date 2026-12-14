from pathlib import Path
import hashlib,csv
base=Path('entrega')
if not base.is_dir(): raise SystemExit('Cree entrega/ y coloque solo su producto final revisado, sin claves.')
out=base/'inventario.csv'
with out.open('w',newline='',encoding='utf-8') as f:
    w=csv.writer(f);w.writerow(['ruta','bytes','sha256'])
    for p in sorted(base.rglob('*')):
        if p.is_file() and p != out:
            b=p.read_bytes();w.writerow([p.relative_to(base).as_posix(),len(b),hashlib.sha256(b).hexdigest()])
print('Inventario generado. Revise que entrega/ no contenga secretos ni estados.')
