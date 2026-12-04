# Agenda: el nombre de quien está de guardia se puede tocar y muestra su teléfono (Llamar / WhatsApp),
# email y, para el administrador, «Editar sus datos». Modo local, datos de ejemplo. Uso: python tests/guardia.py
import sys
from playwright.sync_api import sync_playwright
from comun import SALIDA, RAIZ, url, lanzar, captura, con_gancho
import os

src = open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read()
src = con_gancho(src, "window.__G={get S(){return S},render,guardShifts,get TODAY(){return TODAY}};")
open(os.path.join(SALIDA, 'guardia.html'), 'w', encoding='utf8', newline='').write(src)

fallas = []
def ok(cond, txt):
    print(('OK   ' if cond else 'FALLA ') + txt)
    if not cond: fallas.append(txt)

with sync_playwright() as p:
    b = lanzar(p)
    for ancho in (1300, 390):
        ctx = b.new_context(viewport={'width': ancho, 'height': 900})
        ctx.add_init_script("window.claude={}")  # modo local
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto(url(SALIDA, 'guardia.html')); A.wait_for_timeout(1000)
        A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
        # una guardia de todo el día con la Dra. Ríos y teléfono propio del turno, para no depender de la hora
        A.evaluate("""(()=>{const G=window.__G,S=G.S,u=S.users.find(x=>/R[ií]os/.test(x.name))||S.users.find(x=>x.active);
            S.settings.guard={on:true,sem:[],ex:[{fecha:G.TODAY,desde:'00:00',hasta:'',user:u.id,tipo:'activa',tel:'11 5555-0101'}]};
            G.render()})()""")
        A.evaluate("location.hash='agenda'"); A.wait_for_timeout(400)
        ok(A.locator('.guardl .guardn').count() >= 1, f'el nombre de la guardia se puede tocar ({ancho} px)')
        if A.locator('.guardl .guardn').count():
            captura(A, f'guardia_linea_{ancho}.png')
            nombre = A.locator('.guardl .guardn').first.inner_text()
            A.locator('.guardl .guardn').first.click(); A.wait_for_timeout(300)
            ov = A.locator('#ov.open')
            ok(ov.count() == 1 and nombre in ov.inner_text(), f'abre una ventana con el nombre: {nombre}')
            tel = ov.locator('a[href^="tel:"]').count(); wa = ov.locator('a[href^="https://wa.me/"]').count()
            sin = 'No tiene teléfono cargado' in ov.inner_text()
            ok((tel == 1 and wa == 1) or sin, 'muestra Llamar y WhatsApp (o avisa que no tiene teléfono)')
            ok(ov.locator('[data-act=uname]').count() == 1, 'el administrador ve «Editar sus datos»')
            captura(A, f'guardia_{ancho}.png')
            ov.locator('[data-act=uname]').click(); A.wait_for_timeout(300)
            ok(A.locator('#ov.open form[data-form=uname]').count() == 1, '«Editar sus datos» abre el formulario del personal')
        ok(not errs, f'sin errores de JavaScript ({ancho} px) ' + (str(errs) if errs else ''))
        ctx.close()
    b.close()
sys.exit(1 if fallas else 0)
