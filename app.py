from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit
from pathlib import Path
import json, os, re

def calcular(cantidad, precio):
    try:
        if not re.fullmatch(r"[0-9]+", str(cantidad)):
            raise ValueError('cantidad')
        n, p = int(cantidad), Decimal(str(precio))
        if not 1 <= n <= 100 or not p.is_finite() or not 0 <= p <= 10000:
            raise ValueError('rango')
        return format((n*p).quantize(Decimal('0.01'), rounding=ROUND_HALF_UP), '.2f')
    except (ValueError, InvalidOperation, TypeError):
        raise ValueError('entrada invalida') from None

def conectar():
    import psycopg
    password = Path(os.environ.get('DB_PASSWORD_FILE','secrets/db_app.txt')).read_text().strip()
    return psycopg.connect(host=os.getenv('DB_HOST','db'), port=os.getenv('DB_PORT','5432'),
        dbname='cotizasur', user='cotiza', password=password, connect_timeout=3)

class Handler(BaseHTTPRequestHandler):
    def responder(self, code, body):
        data=json.dumps(body).encode()
        self.send_response(code)
        self.send_header('Content-Type','application/json')
        self.send_header('Content-Length',str(len(data)))
        self.end_headers(); self.wfile.write(data)
    def do_GET(self):
        path=urlsplit(self.path).path
        version=os.getenv('RELEASE_VERSION','v1')
        if path in ('/','/health'):
            return self.responder(200,{'servicio':'CotizaSur','version':version})
        try:
            if path == '/ready':
                with conectar() as c:
                    c.execute('SELECT id FROM cotizaciones LIMIT 1').fetchall()
                return self.responder(200,{'db':'ok','version':version})
            if path == '/cotizaciones':
                with conectar() as c:
                    rows=c.execute('SELECT id,cantidad,precio,total FROM cotizaciones ORDER BY id DESC LIMIT 100').fetchall()
                return self.responder(200,{'version':version,'items':[
                    {'id':r[0],'cantidad':r[1],'precio':str(r[2]),'total':str(r[3])} for r in rows]})
            self.responder(404,{'error':'ruta'})
        except Exception:
            self.responder(503,{'error':'dependencia no disponible'})
    def do_POST(self):
        if urlsplit(self.path).path != '/cotizaciones':
            return self.responder(404,{'error':'ruta'})
        try:
            size=int(self.headers.get('Content-Length','0'))
            if not 0 < size <= 4096: raise ValueError('tamano')
            body=json.loads(self.rfile.read(size))
            if not isinstance(body,dict): raise ValueError('objeto')
            n,p=body.get('cantidad'),body.get('precio')
            total=calcular(n,p)
            if os.getenv('PRICING_MODE','normal') == 'broken': total='0.00'
        except (ValueError,TypeError):
            return self.responder(400,{'error':'entrada invalida'})
        try:
            with conectar() as c:
                row=c.execute('INSERT INTO cotizaciones(cantidad,precio,total) VALUES (%s,%s,%s) RETURNING id',
                              (int(n),Decimal(str(p)),Decimal(total))).fetchone()
            self.responder(201,{'id':row[0],'total':total,'version':os.getenv('RELEASE_VERSION','v1')})
        except Exception:
            self.responder(503,{'error':'dependencia no disponible'})
    def log_message(self, fmt, *args):
        print(json.dumps({'evento':fmt % args}),flush=True)

if __name__ == '__main__':
    ThreadingHTTPServer((os.getenv('BIND_HOST','0.0.0.0'),int(os.getenv('PORT','8080'))),Handler).serve_forever()
