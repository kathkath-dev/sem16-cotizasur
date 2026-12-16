"""Prueba de frontera propia (B. Vega Murga) por HTTP contra la API desplegada.
Complementa checks.py: redondeo HALF_UP en medio centimo, maximos exactos y rechazos justo fuera de rango."""
from urllib.request import Request, urlopen
from urllib.error import HTTPError
import json, os, sys
base = os.getenv('BASE_URL', 'http://127.0.0.1:18016')
casos = [({'cantidad': 1, 'precio': '0.005'}, 201, '0.01'),
         ({'cantidad': 100, 'precio': '10000'}, 201, '1000000.00'),
         ({'cantidad': 101, 'precio': '1'}, 400, None),
         ({'cantidad': 1, 'precio': '10000.01'}, 400, None),
         ({'cantidad': '1.5', 'precio': '1'}, 400, None)]
fallos = 0
for body, code, total in casos:
    req = Request(base + '/cotizaciones', data=json.dumps(body).encode(), headers={'Content-Type': 'application/json'})
    try:
        with urlopen(req, timeout=5) as r:
            st, b = r.status, json.loads(r.read())
    except HTTPError as e:
        st, b = e.code, json.loads(e.read())
    ok = st == code and (total is None or b.get('total') == total)
    fallos += not ok
    print(json.dumps({'entrada': body, 'status': st, 'cuerpo': b, 'cumple': ok}))
sys.exit(1 if fallos else 0)