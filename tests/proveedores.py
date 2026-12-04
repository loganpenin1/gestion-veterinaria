# Productos por proveedor: se tildan desde «Productos (n)» del proveedor o desde el producto,
# y en la compra aparecen primero los de ese proveedor. Modo local. Uso: python tests/proveedores.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import AQUI, SALIDA, url, lanzar

src = open(os.path.join(AQUI, '..', 'index.html'), encoding='utf8').read()
boot = "if(cloudWanted())cloudBoot();else{if(!S.fx1)fixStudies(S);ensureLogins(S);dayClean(S);save();startApp()}"
assert src.count(boot) == 1, 'cambió el arranque de la app: actualizar tests/proveedores.py'
src = src.replace(boot, boot + "\nwindow.__P={get S(){return S}};")
open(os.path.join(SALIDA, 'proveedores.html'), 'w', encoding='utf8').write(src)

fallas = []
def ok(cond, txt):
    print(('OK   ' if cond else 'FALLA ') + txt)
    if not cond: fallas.append(txt)

with sync_playwright() as p:
    b = lanzar(p); ctx = b.new_context(viewport={'width': 1300, 'height': 900}); ctx.add_init_script("window.claude={}")
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda x: A.evaluate('(()=>{const S=window.__P.S;return (' + x + ')})()')
    A.goto(url(SALIDA, 'proveedores.html')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    pv = ev("S.providers.map(p=>p.id)"); pr = ev("[...S.products].sort((a,b)=>a.name.localeCompare(b.name)).map(p=>({id:p.id,name:p.name}))")
    ok(len(pv) >= 2, f'la demo tiene {len(pv)} proveedores')

    # desde el proveedor: buscar y tildar dos productos
    A.evaluate("location.hash='proveedores'"); A.wait_for_timeout(400)
    A.click(f'[data-act=provprods][data-id="{pv[0]}"]'); A.wait_for_timeout(300)
    A.fill('#modal [data-ppf]', pr[0]['name'][:6]); A.wait_for_timeout(100)
    ok(A.locator('#modal .pprow:not([hidden])').count() < len(pr), 'el buscador filtra la lista')
    A.fill('#modal [data-ppf]', '')
    for x in pr[:2]: A.check(f'#modal [name=pp][value="{x["id"]}"]')
    A.screenshot(path=os.path.join(SALIDA, 'prov_productos.png'))
    A.click('#modal button.pri'); A.wait_for_timeout(300)
    ok(ev(f"S.products.filter(p=>(p.provs||[]).includes('{pv[0]}')).length") == 2, 'quedaron 2 productos de ese proveedor')
    ok('Productos (2)' in A.locator(f'[data-act=provprods][data-id="{pv[0]}"]').inner_text(), 'el botón muestra «Productos (2)»')

    # desde el producto: tildar también el segundo proveedor
    A.evaluate("location.hash='stock'"); A.wait_for_timeout(400)
    A.evaluate(f"document.querySelector('[data-act=editprod][data-id=\"{pr[0]['id']}\"]').click()"); A.wait_for_timeout(300)
    ok(A.locator(f'#modal [name=provs][value="{pv[0]}"]').is_checked(), 'en el producto aparece tildado su proveedor')
    A.check(f'#modal [name=provs][value="{pv[1]}"]'); A.click('#modal button.pri'); A.wait_for_timeout(300)
    ok(sorted(ev(f"S.products.find(p=>p.id==='{pr[0]['id']}').provs")) == sorted(pv[:2]), 'un producto puede tener varios proveedores')

    # compra: grupos según el proveedor elegido
    A.evaluate("location.hash='compras'"); A.wait_for_timeout(400)
    A.click('[data-act=compra] >> nth=0'); A.wait_for_timeout(300)
    A.select_option('#modal [name=prov]', pv[0]); A.wait_for_timeout(150)
    grupos = A.evaluate("[...document.querySelectorAll('#modal .cprow select optgroup')].map(g=>g.label+':'+g.children.length)")
    ok(grupos and grupos[0].startswith('De ') and grupos[0].endswith(':2') and any(g.startswith('Sin proveedor fijo') for g in grupos), f'primero los de ese proveedor: {grupos}')
    A.locator('#modal .cprow select').first.select_option(pr[1]['id'])
    A.select_option('#modal [name=prov]', pv[1]); A.wait_for_timeout(150)
    grupos2 = A.evaluate("[...document.querySelectorAll('#modal .cprow select optgroup')].map(g=>g.label+':'+g.children.length)")
    ok(grupos2[0].endswith(':1') and any(g.startswith('De otros') for g in grupos2), f'al cambiar de proveedor cambian los grupos: {grupos2}')
    ok(A.locator('#modal .cprow select').first.input_value() == pr[1]['id'], 'y no se pierde el producto ya elegido')
    A.screenshot(path=os.path.join(SALIDA, 'prov_compra.png'))
    A.click('#modal [data-act=close] >> nth=0'); A.wait_for_timeout(200)

    # borrar y archivar proveedores
    A.evaluate("location.hash='proveedores'"); A.wait_for_timeout(400)
    A.click('[data-act=editprov]:not([data-id])'); A.wait_for_timeout(200)
    A.fill('#modal [name=name]', 'Proveedor de prueba'); A.click('#modal button.pri'); A.wait_for_timeout(300)
    nuevo = ev("S.providers.find(p=>p.name==='Proveedor de prueba').id")
    A.click(f'[data-act=editprov][data-id="{nuevo}"]'); A.wait_for_timeout(200)
    ok(A.locator('#modal [data-act=provdel]').inner_text().strip() == 'Borrar', 'proveedor sin compras: «Borrar»')
    A.click('#modal [data-act=provdel]'); A.wait_for_timeout(200); A.click('#modal [data-act=provdelok]'); A.wait_for_timeout(300)
    ok(ev(f"!S.providers.some(p=>p.id==='{nuevo}')"), 'se borró el proveedor sin compras')
    deudor = ev("S.providers.find(p=>S.purchases.some(x=>x.provId===p.id&&x.total>x.paidAmount))?.id")
    if deudor:
        A.click(f'[data-act=editprov][data-id="{deudor}"]'); A.wait_for_timeout(200); A.click('#modal [data-act=provdel]'); A.wait_for_timeout(200)
        ok('Todavía le debés' in A.locator('#modal').inner_text() and A.locator('#modal [data-act=provdelok]').count() == 0, 'con deuda no deja archivarlo')
        A.click('#modal [data-act=close] >> nth=0'); A.wait_for_timeout(200)
    limpio = ev("S.providers.find(p=>S.purchases.some(x=>x.provId===p.id)&&!S.purchases.some(x=>x.provId===p.id&&x.total>x.paidAmount)).id")
    A.click(f'[data-act=editprov][data-id="{limpio}"]'); A.wait_for_timeout(200); A.click('#modal [data-act=provdel]'); A.wait_for_timeout(200); A.click('#modal [data-act=provdelok]'); A.wait_for_timeout(300)
    ok(ev(f"S.providers.find(p=>p.id==='{limpio}').off===true"), 'con compras y sin deuda: se archiva')
    ok(A.locator(f'[data-act=editprov][data-id="{limpio}"]').count() == 0, 'el archivado no aparece en la lista')
    A.click('[data-act=provarch]'); A.wait_for_timeout(200); A.click(f'[data-act=provrest][data-id="{limpio}"]'); A.wait_for_timeout(300)
    ok(ev(f"!S.providers.find(p=>p.id==='{limpio}').off"), 'se puede restaurar')

    # borrar y archivar productos
    A.evaluate("location.hash='stock'"); A.wait_for_timeout(400)
    A.click('[data-act=editprod]:not([data-id])'); A.wait_for_timeout(200)
    A.fill('#modal [name=name]', 'Producto de prueba'); A.fill('#modal [name=cat]', 'Pruebas'); A.fill('#modal [name=cost]', '10'); A.fill('#modal [name=price]', '20'); A.click('#modal button.pri'); A.wait_for_timeout(300)
    np = ev("S.products.find(p=>p.name==='Producto de prueba').id")
    A.evaluate(f"document.querySelector('[data-act=editprod][data-id=\"{np}\"]').click()"); A.wait_for_timeout(200)
    ok(A.locator('#modal [data-act=proddel]').inner_text().strip() == 'Borrar', 'producto sin uso: «Borrar»')
    A.click('#modal [data-act=proddel]'); A.wait_for_timeout(200); A.click('#modal [data-act=proddelok]'); A.wait_for_timeout(300)
    ok(ev(f"!S.products.some(p=>p.id==='{np}')"), 'se borró el producto sin uso')
    vac = ev("S.products.find(p=>S.apps.some(a=>a.prod===p.id)).id")
    A.evaluate(f"document.querySelector('[data-act=editprod][data-id=\"{vac}\"]').click()"); A.wait_for_timeout(200)
    A.click('#modal [data-act=proddel]'); A.wait_for_timeout(200)
    ok('archiva' in A.locator('#modal').inner_text(), 'producto con historial: se archiva, no se borra')
    A.click('#modal [data-act=proddelok]'); A.wait_for_timeout(300)
    ok(ev(f"S.products.find(p=>p.id==='{vac}').off===true") and A.locator(f'[data-act=editprod][data-id="{vac}"]').count() == 0, 'el archivado sale de la lista de stock')
    A.click('[data-act=prodarch]'); A.wait_for_timeout(200); A.screenshot(path=os.path.join(SALIDA, 'prod_archivados.png'), full_page=True)
    A.click(f'[data-act=prodrest][data-id="{vac}"]'); A.wait_for_timeout(300)
    ok(ev(f"!S.products.find(p=>p.id==='{vac}').off"), 'y se puede restaurar')
    A.evaluate("location.hash='inicio'"); A.wait_for_timeout(300); A.evaluate("location.hash='pacientes'"); A.wait_for_timeout(300)
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
