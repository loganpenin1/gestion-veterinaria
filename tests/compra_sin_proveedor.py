# Nueva compra sin proveedor: se puede elegir «Sin proveedor» (y abrir la compra aunque no haya ningún proveedor
# cargado). Sin proveedor la compra queda pagada (no hay a quién deberle), sale de caja y suma al stock.
# Modo local, datos de ejemplo. Uso: python tests/compra_sin_proveedor.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, url, lanzar, con_gancho, captura

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},render};")
html = os.path.join(SALIDA, 'compra_sin_proveedor.html')
open(html, 'w', encoding='utf8', newline='').write(src)

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script("window.claude={}")  # modo local
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(url(html)); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    A.evaluate("location.hash='compras'"); A.wait_for_timeout(400)

    # 1) con proveedores cargados: se elige «Sin proveedor»
    A.click('[data-act=compra] >> nth=0'); A.wait_for_timeout(300)
    f = A.locator('#modal form[data-form=compra]')
    ok(f.locator('[name=prov] option').first.inner_text() == 'Sin proveedor', 'la lista de proveedores tiene «Sin proveedor»')
    ok(f.locator('[name=prov]').input_value() != '', 'sigue arrancando con un proveedor elegido')
    f.locator('[name=prov]').select_option('')
    ok(f.locator('[name=pagada]').is_disabled() and f.locator('[name=pagada]').is_checked(),
       'sin proveedor, «Pagada hoy» queda tildada y fija')
    ok(f.locator('.cpsinp').is_visible(), 'explica por qué queda pagada')
    pr = A.evaluate("(()=>{const p=window.__T.S.products.find(p=>!p.off);return {id:p.id,stock:p.stock}})()")
    f.locator('.cprow select').first.select_option(pr['id']); f.locator('.cprow [name^=q]').first.fill('3')
    f.locator('.cprow [name^=c]').first.fill('1000')
    captura(A, 'compra_sin_proveedor.png')
    n0 = A.evaluate("window.__T.S.purchases.length")
    f.locator('button.pri').click(); A.wait_for_timeout(400)
    c = A.evaluate("window.__T.S.purchases.at(-1)")
    ok(A.evaluate("window.__T.S.purchases.length") == n0 + 1 and c['provId'] == '' and c['paidAmount'] == c['total'] == 3000,
       f'se registra sin proveedor y pagada: {c["provId"]!r}, {c["total"]}, pagado {c["paidAmount"]}')
    ok(A.evaluate(f"window.__T.S.products.find(p=>p.id==='{pr['id']}').stock") == pr['stock'] + 3, 'suma al stock')
    ok(A.evaluate("window.__T.S.cash.at(-1).concept") == 'Compra sin proveedor', 'sale de caja como «Compra sin proveedor»')
    ok('Sin proveedor' in A.inner_text('main table'), 'en la lista de compras dice «Sin proveedor»')

    # 2) volver a elegir un proveedor destraba «Pagada hoy»
    A.click('[data-act=compra] >> nth=0'); A.wait_for_timeout(300)
    f = A.locator('#modal form[data-form=compra]')
    f.locator('[name=prov]').select_option(''); f.locator('[name=prov]').select_option(index=1)
    ok(not f.locator('[name=pagada]').is_disabled() and f.locator('.cpsinp').is_hidden(), 'con proveedor se puede dejar como deuda')
    A.click('#modal [data-act=close]'); A.wait_for_timeout(200)

    # 3) sin ningún proveedor cargado igual se puede abrir y registrar
    A.evaluate("(()=>{const T=window.__T;T.S.providers.forEach(p=>p.off=true);T.render()})()"); A.wait_for_timeout(300)
    A.click('[data-act=compra] >> nth=0'); A.wait_for_timeout(300)
    f = A.locator('#modal form[data-form=compra]')
    ok(f.count() == 1 and f.locator('[name=prov]').input_value() == '', 'sin proveedores cargados, la compra se abre con «Sin proveedor»')
    f.locator('.cprow select').first.select_option(pr['id']); f.locator('.cprow [name^=q]').first.fill('2')
    f.locator('button.pri').click(); A.wait_for_timeout(400)
    ok(A.evaluate("window.__T.S.purchases.length") == n0 + 2, 'y se registra')
    b.close()
ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
