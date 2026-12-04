# Utilidades compartidas por las pruebas.
import os, json, pathlib
AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.abspath(os.path.join(AQUI, '..'))
SALIDA = os.path.join(AQUI, '_build')   # capturas y archivos temporales (ignorado por git)
os.makedirs(SALIDA, exist_ok=True)

def url(*partes):
    return pathlib.Path(os.path.join(*partes)).resolve().as_uri()

def lanzar(p):
    # En Linux con Chrome instalado se puede usar CHROME=/usr/bin/google-chrome; si no, el Chromium de Playwright.
    exe = os.environ.get('CHROME')
    return p.chromium.launch(executable_path=exe, args=['--no-sandbox']) if exe else p.chromium.launch()

def init_db(extra=None):
    """Script que carga la base falsa (tests/fixtures/mockdb.json) antes de abrir la app."""
    db = json.load(open(os.path.join(AQUI, 'fixtures', 'mockdb.json'), encoding='utf8'))
    if extra: extra(db)
    return ("try{if(!localStorage.getItem('mockdb2')){localStorage.setItem('mockdb2'," + json.dumps(json.dumps(db)) +
            ");localStorage.setItem('mocknoauto','1')}}catch(e){}")

def captura(page, nombre):
    page.screenshot(path=os.path.join(SALIDA, nombre))
