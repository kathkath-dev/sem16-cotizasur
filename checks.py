from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import json, os, time, argparse
parser=argparse.ArgumentParser()
parser.add_argument('--verify-id',type=int)
args=parser.parse_args()
base=os.getenv('BASE_URL','http://127.0.0.1:18016')
version=os.getenv('EXPECTED_VERSION','v1')
def request(path, body=None):
    data=None if body is None else json.dumps(body).encode()
    req=Request(base+path,data=data,headers={'Content-Type':'application/json'})
    try:
        with urlopen(req,timeout=5) as r: return r.status,json.loads(r.read())
    except HTTPError as e: return e.code,json.loads(e.read())
for i in range(60):
    try:
        if request('/ready')[0]==200: break
    except (OSError,URLError): pass
    time.sleep(1)
else: raise SystemExit('Base o API no disponible')
if args.verify_id is not None:
    code,b=request('/cotizaciones')
    ok=code==200 and any(x['id']==args.verify_id and x['total']=='30.00' for x in b.get('items',[]))
    print(json.dumps({'persistencia_id':args.verify_id,'cumple':ok}))
    raise SystemExit(0 if ok else 1)
cases=[('/',None,200,None),('/health',None,200,None),('/ready',None,200,None),
 ('/cotizaciones',{'cantidad':3,'precio':'10'},201,'31.00'),
 ('/cotizaciones',{'cantidad':3,'precio':'0.10'},201,'0.30'),
 ('/cotizaciones',{'cantidad':1,'precio':'1.005'},201,'1.01'),
 ('/cotizaciones',{'cantidad':0,'precio':'10'},400,None),
 ('/cotizaciones',{'cantidad':1,'precio':'NaN'},400,None),('/no-existe',None,404,None)]
failed=0; saved=None
for path,body,code,total in cases:
    status,b=request(path,body)
    ok=status==code
    if code in (200,201): ok=ok and b.get('version')==version
    if total is not None: ok=ok and b.get('total')==total
    if total=='30.00' and status==201: saved=b.get('id')
    failed += not ok
    print(json.dumps({'ruta':path,'status':status,'cuerpo':b,'cumple':ok}))
status,b=request('/cotizaciones')
ok=status==200 and any(x['id']==saved and x['total']=='30.00' for x in b.get('items',[]))
failed+=not ok
print(json.dumps({'lectura_id':saved,'cumple':ok}))
raise SystemExit(1 if failed else 0)
