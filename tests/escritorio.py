# Programa de escritorio (desktop/, VetHub.exe): abre la página en su ventana, botón de pantalla completa,
# WhatsApp y otros links se abren afuera. Usa la nube FALSA, nunca la real.
# Necesita las herramientas del programa (una vez: cd desktop && npm install).
# Antes: python tests/build.py   ·   Uso: python tests/escritorio.py
import sys, os, time, subprocess, shutil
from playwright.sync_api import sync_playwright
from comun import AQUI, RAIZ, SALIDA, url, init_db

ELECTRON = os.path.join(RAIZ, 'desktop', 'node_modules', 'electron', 'dist', 'electron.exe')
if not os.path.exists(ELECTRON):
    print('SALTEADA: faltan las herramientas del programa (cd desktop && npm install)'); sys.exit(0)

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

# La página de prueba: la app con la nube falsa ya cargada (Electron abre la ventana antes de poder inyectar scripts)
src = open(os.path.join(SALIDA, 'cloudtest.html'), encoding='utf8').read()
mock = open(os.path.join(AQUI, 'mock.js'), encoding='utf8').read()
src = src.replace('<head>', '<head><script>' + init_db() + '\n' + mock + '</script>', 1)
open(os.path.join(SALIDA, 'escritorio.html'), 'w', encoding='utf8').write(src)

LINKS = os.path.join(SALIDA, 'escritorio_links.txt')
PERFIL = os.path.join(SALIDA, 'escritorio_perfil')  # perfil limpio en cada corrida
shutil.rmtree(PERFIL, ignore_errors=True)
if os.path.exists(LINKS): os.remove(LINKS)
prog = subprocess.Popen([ELECTRON, '--remote-debugging-port=9334', os.path.join(RAIZ, 'desktop')],
                        env={**os.environ, 'VETHUB_URL': url(SALIDA, 'escritorio.html'), 'VETHUB_PRUEBA_LINKS': LINKS, 'VETHUB_PERFIL': PERFIL})
try:
  with sync_playwright() as p:
    for _ in range(60):
        try: b = p.chromium.connect_over_cdp('http://127.0.0.1:9334'); break
        except Exception: time.sleep(0.5)
    ctx = b.contexts[0]
    for _ in range(40):
        if ctx.pages: break
        time.sleep(0.5)
    A = ctx.pages[0]; errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.wait_for_selector('#login [name=u]', timeout=20000); A.wait_for_timeout(500)
    ok('VetHubApp/' in A.evaluate('navigator.userAgent'), 'la página sabe que está en el programa')
    ok(A.evaluate('typeof window.vethubApp.fullscreen') == 'function', 'puede pedir pantalla completa')
    FULL = 'innerHeight === screen.height && innerWidth === screen.width'
    def full(quiero):  # espera hasta 6 s a que la ventana cambie
        try: A.wait_for_function(FULL if quiero else '!(' + FULL + ')', timeout=6000); return True
        except Exception: return False

    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'soporte123'); A.click('#login .lgbtn')
    A.wait_for_selector('.vstop [data-act=fullscr]', timeout=15000)
    ok(True, 'pantalla de veterinarias: está el botón de pantalla completa')
    A.click('.vstop [data-act=fullscr]')
    ok(full(True), 'el botón pone la ventana en pantalla completa')
    A.screenshot(path=os.path.join(SALIDA, 'escritorio_vets.png'))
    A.click('.vstop [data-act=fullscr]')
    ok(full(False), 'y la saca')

    # links de afuera: se abren en el navegador, no adentro del programa
    A.evaluate("window.open('https://wa.me/5490000000000?text=hola','_blank')"); A.wait_for_timeout(500)
    A.evaluate("(()=>{const w=window.open('','_blank');setTimeout(()=>{w.location.href='https://wa.me/5490000000001'},200)})()"); A.wait_for_timeout(2000)
    ext = open(LINKS, encoding='utf8').read() if os.path.exists(LINKS) else ''
    ok('5490000000000' in ext, 'WhatsApp directo: se abre afuera')
    ok('5490000000001' in ext, 'WhatsApp con ventana previa: se abre afuera')
    ok(len(ctx.pages) == 1, f'no quedan ventanas vacías abiertas ({len(ctx.pages)})')

    # adentro de una vete: el botón de la barra de arriba
    A.click('[data-act=vetgo][data-id=demo]'); A.wait_for_timeout(500)
    if A.locator('[data-act=vetmode][data-m=soporte]').count(): A.click('[data-act=vetmode][data-m=soporte]')
    A.wait_for_function('window.__T&&window.__T.CL.ready', timeout=15000); A.wait_for_timeout(800)
    ok(A.locator('.top .fsb').is_visible(), 'adentro de la vete: botón de pantalla completa arriba')
    A.screenshot(path=os.path.join(SALIDA, 'escritorio_vete.png'))
finally:
    prog.kill()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
