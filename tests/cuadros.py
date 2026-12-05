# Inicio: ningún texto se sale de los cuadros (rótulos largos como «Desparasitaciones», montos grandes de Caja chica),
# del celular a la pantalla grande. Modo local, datos de ejemplo. Uso: python tests/cuadros.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, url, lanzar, con_gancho

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},get P(){return P},render,BR,get TODAY(){return TODAY}};")
html = os.path.join(SALIDA, 'cuadros.html')
open(html, 'w', encoding='utf8', newline='').write(src)

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

with sync_playwright() as p:
    b = lanzar(p)
    for ancho in (360, 390, 600, 820, 1024, 1300, 1600):
        ctx = b.new_context(viewport={'width': ancho, 'height': 900})
        ctx.add_init_script("window.claude={}")  # modo local
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto(url(html)); A.wait_for_timeout(900)
        A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
        # todos los cuadros a la vista y una caja con un saldo grande
        A.evaluate("""(()=>{const T=window.__T,S=T.S;T.P.tiles.forEach(t=>t.on=true);
            S.cajaOpen[T.BR()]={date:T.TODAY,amount:840000,time:'08:00',who:'x'};
            S.cash.push({br:T.BR(),id:'zz',date:T.TODAY,type:'in',amount:12345678,concept:'prueba'});
            location.hash='inicio';T.render()})()"""); A.wait_for_timeout(500)
        mal = A.evaluate("""[...document.querySelectorAll('.tile')].flatMap(t=>{const r=t.getBoundingClientRect(),o=[];
            if(t.scrollWidth>t.clientWidth+1)o.push(t.dataset.id+': el cuadro tiene scroll');
            t.querySelectorAll('.tn,.tl,.ts,.tt').forEach(e=>{const q=e.getBoundingClientRect();
              if(e.scrollWidth>e.clientWidth+1||q.right>r.right+1||q.left<r.left-1)o.push(t.dataset.id+': «'+e.textContent+'» se sale')});return o})""")
        ok(not mal, f'{ancho} px: nada se sale de los cuadros ' + ('; '.join(mal) if mal else ''))
        ok(not errs, f'{ancho} px: sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
        if ancho in (390, 1300): A.locator('.tiles').screenshot(path=os.path.join(SALIDA, f'cuadros_{ancho}.png'))
        ctx.close()
    b.close()
sys.exit(1 if fallas else 0)
