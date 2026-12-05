# Ficha de la mascota: el recuadro «Dueño» tiene «Otras mascotas +» y «Próximos turnos +», desplegables y cerrados
# de entrada; las otras mascotas se abren con un toque, hay «Agregar otra mascota» y «Dar turno», y al ir al perfil del dueño el botón de volver regresa a la historia clínica.
# Uso: python tests/otras_mascotas.py   (modo local, sin nube)
import sys, os, pathlib
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, lanzar, con_gancho

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},get U(){return U},openFicha,openCliente};")
html = os.path.join(SALIDA, 'otras_mascotas.html')
open(html, 'w', encoding='utf8', newline='').write(src)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1400, 'height': 1000})
    ctx.add_init_script("window.claude={}")
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(pathlib.Path(html).as_uri()); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    E = A.evaluate

    # una mascota cuyo dueño tiene otras
    pid, hermanos = E("""(()=>{const S=window.__T.S;const by={};for(const p of S.pets)(by[p.clientId]=by[p.clientId]||[]).push(p.id);
      const p=S.pets.find(p=>by[p.clientId].length>1);return [p.id,by[p.clientId].filter(x=>x!==p.id)]})()""")
    E(f"window.__T.openFicha('{pid}')"); A.wait_for_timeout(400)
    caja = A.locator('section.panel', has=A.locator('h2', has_text='Dueño'))
    ok(caja.locator('[data-act=duetog]').count() == 2 and caja.locator('.otra').count() == 0 and caja.locator('.nturn').count() == 0,
       'de entrada «Otras mascotas» y «Próximos turnos» están cerrados')
    ok(str(len(hermanos)) in caja.locator('[data-k=otras]').inner_text() and '+' in caja.locator('[data-k=otras]').inner_text(), 'el título muestra cuántas son y el «+»')
    caja.screenshot(path=os.path.join(SALIDA, 'otras_mascotas_cerrado.png'))
    y0 = E("scrollY")
    caja.locator('[data-k=otras]').click(); A.wait_for_timeout(300)
    ok(abs(E("scrollY") - y0) < 5, 'abrir el desplegable no mueve la pantalla')
    ok(caja.locator('.otra').count() == len(hermanos), f'el recuadro «Dueño» lista las otras {len(hermanos)} mascota(s)')
    ok(caja.locator('[data-act=addpet]').count() == 1, 'tiene «Agregar otra mascota»')
    caja.locator('[data-k=turnos]').click(); A.wait_for_timeout(300)
    ok(caja.locator('[data-act=newappt]').count() == 1 and '−' in caja.locator('[data-k=turnos]').inner_text(), '«Próximos turnos» se abre, con «Dar turno»')
    caja.screenshot(path=os.path.join(SALIDA, 'otras_mascotas.png'))
    caja.locator('[data-k=turnos]').click(); A.wait_for_timeout(300)
    ok(caja.locator('[data-act=newappt]').count() == 0, 'y se vuelve a cerrar')

    caja.locator('.otra').first.click(); A.wait_for_timeout(400)
    ok(E("window.__T.U.view") == 'ficha' and E("window.__T.U.petId") == hermanos[0], 'tocar otra mascota abre su ficha')

    # perfil del dueño y volver
    E(f"window.__T.openFicha('{pid}')"); A.wait_for_timeout(400)
    nombre = E(f"window.__T.S.pets.find(p=>p.id==='{pid}').name")
    A.locator('section.panel', has=A.locator('h2', has_text='Dueño')).locator('[data-act=cliente]').click(); A.wait_for_timeout(400)
    ok(E("window.__T.U.view") == 'cliente', 'tocar el nombre del dueño abre su perfil')
    back = A.locator('.back').first
    ok(nombre in back.inner_text(), f'el botón de volver dice que vuelve a {nombre} ({back.inner_text()!r})')
    back.click(); A.wait_for_timeout(400)
    ok(E("window.__T.U.view") == 'ficha' and E("window.__T.U.petId") == pid, 'volver regresa a la historia clínica de esa mascota')

    # entrando al dueño desde otra pantalla, volver sigue yendo a la lista
    E("location.hash='inicio'"); A.wait_for_timeout(300)
    E("window.__T.openCliente(window.__T.S.clients[0].id)"); A.wait_for_timeout(400)
    ok('Clientes y mascotas' in A.locator('.back').first.inner_text(), 'desde otra pantalla, volver lleva a «Clientes y mascotas»')

    # mascota sola: igual ofrece agregar otra
    solo = E("""(()=>{const S=window.__T.S;const by={};for(const p of S.pets)by[p.clientId]=(by[p.clientId]||0)+1;const p=S.pets.find(p=>by[p.clientId]===1);return p&&p.id})()""")
    if solo:
        E(f"window.__T.openFicha('{solo}')"); A.wait_for_timeout(400)
        caja = A.locator('section.panel', has=A.locator('h2', has_text='Dueño'))
        ok(caja.locator('.otra').count() == 0 and caja.locator('[data-act=addpet]').count() == 1, 'si es la única mascota, solo aparece «Agregar otra mascota»')
        caja.locator('[data-act=addpet]').click(); A.wait_for_timeout(400)
        ok(A.locator('#modal form').count() > 0, '«Agregar otra mascota» abre el formulario')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
