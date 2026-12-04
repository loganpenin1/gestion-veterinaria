# Nueva compra: arranca con un producto, se suman filas con «+ Agregar producto», se quitan con ×,
# completa el costo al elegir el producto, muestra el total y suma al stock. Modo local. Uso: python tests/compras.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import AQUI, SALIDA, url, lanzar

src = open(os.path.join(AQUI, '..', 'index.html'), encoding='utf8').read()
boot = "if(cloudWanted())cloudBoot();else{if(!S.fx1)fixStudies(S);ensureLogins(S);dayClean(S);save();startApp()}"
assert src.count(boot) == 1, 'cambió el arranque de la app: actualizar tests/compras.py'
src = src.replace(boot, boot + "\nwindow.__C={get S(){return S}};")
open(os.path.join(SALIDA, 'compras.html'), 'w', encoding='utf8').write(src)

fallas = []
def ok(cond, txt):
    print(('OK   ' if cond else 'FALLA ') + txt)
    if not cond: fallas.append(txt)

with sync_playwright() as p:
    b = lanzar(p)
    for ancho in (1300, 390):
        ctx = b.new_context(viewport={'width': ancho, 'height': 900}); ctx.add_init_script("window.claude={}")
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto(url(SALIDA, 'compras.html')); A.wait_for_timeout(1000)
        A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
        A.evaluate("location.hash='compras'"); A.wait_for_timeout(400)
        A.click('[data-act=compra] >> nth=0'); A.wait_for_timeout(300)
        f = A.locator('#modal form[data-form=compra]'); filas = f.locator('.cprow')
        if ancho == 1300:
            ok(filas.count() == 1, 'arranca con un solo producto')
            ok(f.locator('.cprow [data-cpdel]').first.is_hidden(), 'con una sola fila no se puede quitar')
        prods = A.evaluate("window.__C.S.products.slice(0,3).map(p=>({id:p.id,stock:p.stock,cost:p.cost}))")
        for _ in range(2): f.locator('[data-cpadd]').click(); A.wait_for_timeout(100)
        ok(filas.count() == 3, f'«+ Agregar producto» suma filas ({ancho} px)')
        for i, pr in enumerate(prods):
            filas.nth(i).locator('select').select_option(pr['id']); filas.nth(i).locator('[name^=q]').fill(str(i + 2))
        A.wait_for_timeout(100)
        if ancho == 1300:
            ok(filas.nth(0).locator('[name^=c]').input_value() == str(prods[0]['cost']), 'al elegir el producto completa su costo')
            ok('Total' in f.locator('.cptot').inner_text(), 'muestra el total: ' + f.locator('.cptot').inner_text())
        A.screenshot(path=os.path.join(SALIDA, f'compra_{ancho}.png'))
        if ancho == 1300:
            filas.nth(1).locator('[data-cpdel]').click(); A.wait_for_timeout(100)
            ok(filas.count() == 2, 'la × quita una fila')
            f.locator('button.pri').click(); A.wait_for_timeout(400)
            st = A.evaluate("window.__C.S.products.slice(0,3).map(p=>p.stock)")
            ok(st[0] == prods[0]['stock'] + 2 and st[1] == prods[1]['stock'] and st[2] == prods[2]['stock'] + 4, f'suma al stock solo lo que quedó: {st}')
            A.click('[data-act=compra] >> nth=0'); A.wait_for_timeout(300); f = A.locator('#modal form[data-form=compra]')
            for _ in range(70):
                if f.locator('[data-cpadd]').is_hidden(): break
                f.locator('[data-cpadd]').click()
            ok(f.locator('.cprow').count() == 60, f'tope de 60 productos por compra ({f.locator(".cprow").count()})')
        ok(not errs, f'sin errores de JavaScript ({ancho} px) ' + ('; '.join(errs) if errs else ''))
        ctx.close()
    b.close()
sys.exit(1 if fallas else 0)
