from pathlib import Path
import secrets
p=Path('secrets'); p.mkdir(exist_ok=True)
for name in ['db_admin','db_app']:
    f=p/(name+'.txt')
    if not f.exists(): f.write_text(secrets.token_hex(24),encoding='ascii')
print('Archivos locales preparados. No se muestran valores ni se reemplazan los existentes.')
