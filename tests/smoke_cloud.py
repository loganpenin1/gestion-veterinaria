# Prueba en modo nube con Supabase FALSO (no toca la base real):
# entra como vet1 en la «Veterinaria Demo», crea un cliente, recarga y verifica que se guardó
# en la nube falsa; después muestra un aviso general y comprueba que se puede cerrar.
# Antes: python tests/build.py   ·   Uso: python tests/smoke_cloud.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import AQUI, url, lanzar, init_db, captura

def con_aviso(db):
    db.setdefault('sistema', {})['aviso'] = {'clave': 'aviso', 'valor': {'id': 'av1', 'texto': 'Aviso de prueba.', 'hasta': ''}}

PAGINA = url(AQUI, '_build', 'cloudtest.html')
fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 800})
    ctx.add_init_script(init_db(con_aviso)); ctx.add_init_script(path=os.path.join(AQUI, 'mock.js'))
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    listo = lambda: (A.wait_for_function('window.__T&&window.__T.CL.ready', timeout=15000), A.wait_for_timeout(2000))
    A.goto(PAGINA); A.wait_for_timeout(900)
    A.fill('#login [name=u]', 'vet1'); A.fill('#login [name=p]', 'prueba123'); A.click('#login .lgbtn'); listo()
    ok(A.evaluate("window.__T.A.vet") == 'demo', 'entró a la veterinaria demo')
    ok(A.locator('#avisobar').count() == 1, 'se ve el aviso general')
    A.click('[data-act=avisook]'); A.wait_for_timeout(200)
    n = A.evaluate("window.__T.S.clients.length")
    A.evaluate("(()=>{const T=window.__T;T.S.clients.push({id:'cprueba',name:'Cliente De Prueba',tel:'',email:''});T.save()})()")
    A.wait_for_timeout(2500)
    A.reload(); listo()
    ok(A.evaluate("window.__T.S.clients.some(c=>c.id==='cprueba')"), 'el cliente nuevo sigue después de recargar')
    ok(A.evaluate("window.__T.S.clients.length") == n + 1, 'no se duplicaron clientes')
    ok(A.locator('#avisobar').count() == 0, 'el aviso cerrado no vuelve a aparecer')
    en_nube = A.evaluate("Object.values(JSON.parse(localStorage.getItem('mockdb2')).registros).some(r=>r.vet_id==='demo'&&r.col==='clients'&&r.id==='cprueba')")
    ok(en_nube, 'el cliente quedó guardado en la nube (falsa)')
    captura(A, 'cloud_final.png')
    b.close()
ok(not errs, 'sin errores de JavaScript ' + (str(errs) if errs else ''))
sys.exit(1 if fallas else 0)
