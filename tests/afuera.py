# Pantallas de afuera (login, veterinarias): título «VetHub» y tema propio, no los de la última vete abierta.
# Antes: python tests/build.py   ·   Uso: python tests/afuera.py
import sys, os, json
from playwright.sync_api import sync_playwright
from comun import AQUI, url, lanzar, init_db, captura

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

# Lo que deja en el navegador haber usado otra vete: su nombre, tema claro y otro color
ANTES = json.dumps({'tiles': [], 'theme': 'light', 'clinic': 'Veterinaria Anterior', 'accent': '#C2410C'})
PREVIA = "try{if(!localStorage.getItem('vete-apariencia-v1'))localStorage.setItem('vete-apariencia-v1'," + json.dumps(ANTES) + ")}catch(e){}"
TEMA = "document.documentElement.dataset.apTheme || 'auto'"

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 800}, color_scheme='dark')
    ctx.add_init_script(init_db()); ctx.add_init_script(PREVIA); ctx.add_init_script(path=os.path.join(AQUI, 'mock.js'))
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(url(AQUI, '_build', 'cloudtest.html')); A.wait_for_selector('#login [name=u]'); A.wait_for_timeout(500)
    ok(A.title() == 'VetHub', f'login: la pestaña dice «VetHub» ({A.title()})')
    ok(A.evaluate(TEMA) == 'auto', 'login: sin elegir tema, sigue el de Windows (acá oscuro), no el claro de la vete anterior')

    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'soporte123'); A.click('#login .lgbtn')
    A.wait_for_selector('[data-act=sptheme]', timeout=15000)
    ok(A.title() == 'VetHub', f'veterinarias: la pestaña dice «VetHub» ({A.title()})')
    A.click('[data-act=sptheme]'); A.wait_for_timeout(200)
    ok(A.evaluate(TEMA) == 'light' and A.evaluate("localStorage.getItem('vethub-tema-afuera')") == 'light', 'el botón luna/sol cambia el tema y lo recuerda')

    A.click('[data-act=vetgo][data-id=demo]'); A.wait_for_timeout(500)
    if A.locator('[data-act=vetmode][data-m=soporte]').count(): A.click('[data-act=vetmode][data-m=soporte]')
    A.wait_for_function('window.__T&&window.__T.CL.ready', timeout=15000); A.wait_for_timeout(800)
    adentro = A.title()
    ok(adentro.endswith('· VetHub') and adentro != 'VetHub', f'adentro de la vete: la pestaña lleva su nombre ({adentro})')

    A.evaluate("document.querySelector('[data-act=vetswitch]').click()"); A.wait_for_selector('[data-act=sptheme]', timeout=15000); A.wait_for_timeout(300)
    ok(A.title() == 'VetHub', f'al volver a veterinarias: «VetHub» otra vez ({A.title()})')
    ok(A.evaluate(TEMA) == 'light', 'y vuelve el tema elegido afuera')
    A.reload(); A.wait_for_timeout(2500)
    ok(A.title() == 'VetHub' and A.evaluate(TEMA) == 'light', f'después de recargar, igual ({A.title()}, {A.evaluate(TEMA)})')
    captura(A, 'afuera.png')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
