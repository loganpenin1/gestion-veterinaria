# Entrar como soporte NO cambia la «Última actividad» de la vete; en «control total», solo si se hace algo.
# Antes: python tests/build.py   ·   Uso: python tests/actividad_soporte.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import AQUI, url, lanzar, init_db, captura

HACE_3_DIAS = '2026-01-01T12:00:00.000Z'
def viejo(db):
    for r in db['registros'].values(): r['updated_at'] = HACE_3_DIAS; r['updated_by'] = 'c-vieja'

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 800})
    ctx.add_init_script(init_db(viejo)); ctx.add_init_script(path=os.path.join(AQUI, 'mock.js'))
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(url(AQUI, '_build', 'cloudtest.html')); A.wait_for_timeout(900)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'soporte123'); A.click('#login .lgbtn'); A.wait_for_timeout(1500)
    antes = A.inner_text('[data-act=vetgo][data-id=demo]')
    ok('Última actividad' in antes and 'recién' not in antes, 'antes: ' + antes.replace('\n', ' | '))
    ok(A.locator('.vver').count() == 1 and A.inner_text('.vver').startswith('VetHub '), 'versión abajo a la derecha: ' + (A.inner_text('.vver') if A.locator('.vver').count() else '-'))
    A.click('[data-act=vetgo][data-id=demo]'); A.wait_for_timeout(500)
    if A.locator('[data-act=vetmode][data-m=soporte]').count(): A.click('[data-act=vetmode][data-m=soporte]')
    A.wait_for_function('window.__T&&window.__T.CL.ready', timeout=15000); A.wait_for_timeout(1500)
    A.evaluate("(()=>{const T=window.__T;T.S.clients.push({id:'csop',name:'Cliente Soporte',tel:'',email:''});T.save()})()"); A.wait_for_timeout(2500)
    by = A.evaluate("Object.values(JSON.parse(localStorage.getItem('mockdb2')).registros).filter(r=>r.id==='csop').map(r=>r.updated_by)")
    ok(by and by[0].startswith('soporte~'), 'el guardado de soporte queda marcado: ' + str(by))
    A.evaluate("window.__T&&0"); A.goto(url(AQUI, '_build', 'cloudtest.html')); A.wait_for_timeout(1500)
    if A.locator('[data-act=vetback]').count(): A.click('[data-act=vetback]'); A.wait_for_timeout(1500)
    if A.locator('[data-act=vetgo][data-id=demo]').count():
        despues = A.inner_text('[data-act=vetgo][data-id=demo]')
        ok(despues == antes, 'después de entrar como soporte no cambió: ' + despues.replace('\n', ' | '))
    else:
        ok(False, 'no volvió a la pantalla de veterinarias')
    captura(A, 'actividad_soporte.png')
    def panel():
        A.goto(url(AQUI, '_build', 'cloudtest.html')); A.wait_for_timeout(1500)
        if A.locator('[data-act=vetback]').count(): A.click('[data-act=vetback]'); A.wait_for_timeout(1500)
        return A.inner_text('[data-act=vetgo][data-id=demo]') if A.locator('[data-act=vetgo][data-id=demo]').count() else ''
    def total():
        A.click('[data-act=vetgo][data-id=demo]'); A.wait_for_timeout(500)
        A.click('[data-act=vetmode][data-m=total]')
        A.wait_for_function('window.__T&&window.__T.CL.ready', timeout=15000); A.wait_for_timeout(2500)
    # control total sin tocar nada: lo que se guarda solo por entrar (ingreso, usuario Soporte) no cuenta
    total()
    solo = panel()
    ok(solo == antes, 'entrar en control total sin hacer nada no cambia la actividad: ' + solo.replace('\n', ' | '))
    # control total haciendo algo: cuenta como actividad
    total()
    A.keyboard.press('Shift')
    A.evaluate("(()=>{const T=window.__T;T.S.clients.push({id:'ctot',name:'Cliente Total',tel:'',email:''});T.save()})()"); A.wait_for_timeout(2500)
    by = A.evaluate("Object.values(JSON.parse(localStorage.getItem('mockdb2')).registros).filter(r=>r.id==='ctot').map(r=>r.updated_by)")
    ok(by and not by[0].startswith('soporte'), 'en control total el guardado no queda marcado como soporte: ' + str(by))
    hizo = panel()
    ok('recién' in hizo, 'después de cambiar algo en control total la «Última actividad» se actualiza: ' + hizo.replace('\n', ' | '))
    b.close()
ok(not errs, 'sin errores de JavaScript ' + (str(errs) if errs else ''))
sys.exit(1 if fallas else 0)
