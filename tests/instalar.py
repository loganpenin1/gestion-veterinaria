# App de escritorio (experimental): el botón «Instalar en esta compu» aparece solo en el Panel de soporte
# y solo si el navegador ofrece instalarla. Las vetes no ven nada.
# Antes: python tests/build.py   ·   Uso: python tests/instalar.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import AQUI, url, lanzar, init_db, captura

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

# Simula el aviso del navegador (beforeinstallprompt) con un evento falso que anota si se llamó a prompt().
FALSO = """(()=>{const e=new Event('beforeinstallprompt',{cancelable:true});e.prompt=()=>{window.__prompt=(window.__prompt||0)+1};
e.userChoice=Promise.resolve({outcome:'accepted'});window.dispatchEvent(e);return e.defaultPrevented})()"""

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script(init_db()); ctx.add_init_script(path=os.path.join(AQUI, 'mock.js'))
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(url(AQUI, '_build', 'cloudtest.html')); A.wait_for_timeout(900)

    # usuario de una vete: el aviso del navegador se frena y no aparece ningún botón de instalar
    A.fill('#login [name=u]', 'vet1'); A.fill('#login [name=p]', 'prueba123'); A.click('#login .lgbtn')
    A.wait_for_function('window.__T&&window.__T.CL.ready', timeout=15000); A.wait_for_timeout(800)
    ok(A.evaluate(FALSO) is True, 'el cartel automático del navegador se frena')
    ok(A.locator('[data-act=spinstall], #instsec').count() == 0, 'la vete no ve ninguna opción de instalar')
    b.close()

    # soporte: en el Panel aparece la sección; sin aviso del navegador, solo las instrucciones
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script(init_db()); ctx.add_init_script(path=os.path.join(AQUI, 'mock.js'))
    A = ctx.new_page(); A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(url(AQUI, '_build', 'cloudtest.html')); A.wait_for_timeout(900)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'soporte123'); A.click('#login .lgbtn'); A.wait_for_timeout(1500)
    ok(A.locator('[data-act=spinstall]').count() == 0, 'la pantalla de veterinarias no tiene botón de instalar')
    A.click('[data-act=spdash]'); A.wait_for_selector('#instsec', timeout=10000)
    t = A.inner_text('#instsec')
    ok('Experimental' in t and 'Instalar página como app' in t and A.locator('[data-act=spinstall]').count() == 0,
       'sin aviso del navegador: muestra cómo instalarla a mano')
    ok(A.locator('#instsec a[href$="releases/latest/download/VetHub-Instalador.exe"]').count() == 1, 'y el link para bajar el programa para Windows')
    A.evaluate(FALSO); A.wait_for_timeout(200)
    ok(A.locator('#instsec [data-act=spinstall]').count() == 1, 'con aviso del navegador: aparece «Instalar en esta compu»')
    A.locator('#instsec').scroll_into_view_if_needed(); captura(A, 'instalar_panel.png')
    A.click('#instsec [data-act=spinstall]'); A.wait_for_timeout(400)
    ok(A.evaluate('window.__prompt') == 1, 'el botón abre el instalador del navegador')
    ok(A.locator('#instsec [data-act=spinstall]').count() == 0, 'después de usarlo, el botón se va')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
