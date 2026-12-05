# Mostrador: renglón con monto a mano (desde el ticket o desde una búsqueda sin resultados; la vete lo puede apagar), cartel grande de venta
# cobrada, «Últimas ventas» con la recién hecha resaltada, y «Registrar ingreso» en la caja.
# Uso: python tests/mostrador.py   (modo local, sin nube)
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, lanzar, con_gancho

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},get U(){return U},render};")
html = os.path.join(SALIDA, 'mostrador.html')
open(html, 'w', encoding='utf8', newline='').write(src)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 1000})
    ctx.add_init_script("window.claude={}")
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('file:///' + html.replace('\\', '/')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    E = A.evaluate
    # un grupo con descuento en todo, para ver que no toca el monto a mano
    E("""(()=>{const S=window.__T.S;S.settings.precios={grupos:[{id:'g1',name:'Protectora',pct:20,cats:[]}],rec:{},promos:[]};
      S.clients.push({id:'mc1',name:'Cliente Prueba Mostrador',tel:'11 0000-0002',dni:'',email:'',since:'2026-01-01',grupo:'g1'});
      const U=window.__T.U;U.cart=[];U.saleClient='mc1';U.pay='Efectivo';U.ps=''})()""")
    E("location.hash='mostrador'"); A.wait_for_timeout(300)

    # 1) desde el ticket
    A.click('.pos [data-act=libre]'); A.wait_for_selector('form[data-form=libre]')
    A.fill('form[data-form=libre] [name=name]', 'Collar de cuero'); A.fill('form[data-form=libre] [name=amount]', '12.500')
    A.click('form[data-form=libre] .btn.pri'); A.wait_for_timeout(300)
    l = E("window.__T.U.cart[0]")
    ok(l and l['name'] == 'Collar de cuero' and l['price'] == 12500 and not l.get('desc'), f'monto a mano: «Collar de cuero» $12.500, sin el descuento del grupo ({l})')

    # 2) desde una búsqueda sin resultados, con el texto ya puesto
    A.fill('#ps', 'flete a domicilio'); A.wait_for_timeout(300)
    A.click('#catalog [data-act=libre]'); A.wait_for_selector('form[data-form=libre]')
    ok(A.input_value('form[data-form=libre] [name=name]') == 'flete a domicilio', 'la búsqueda sin resultados ofrece cobrarlo con monto a mano')
    A.fill('form[data-form=libre] [name=amount]', '3000'); A.click('form[data-form=libre] .btn.pri'); A.wait_for_timeout(300)
    ok(E("window.__T.U.cart.length") == 2 and E("window.__T.U.ps") == '', 'se suma al ticket y se limpia la búsqueda')
    A.locator('section.panel:has(h2:text-is("Ticket"))').screenshot(path=os.path.join(SALIDA, 'mostrador_libre.png'))

    # 3) cobrar: cartel grande y registro abajo
    n0 = E("window.__T.S.sales.length"); c0 = E("window.__T.S.cash.length")
    A.click('[data-act=cobrar]'); A.wait_for_timeout(500)
    ok(A.locator('.okhero').count() == 1 and 'Venta cobrada' in A.inner_text('.okhero') and '15.500' in A.inner_text('.okhero'), 'al cobrar sale el cartel grande «Venta cobrada $ 15.500»')
    A.locator('.modal').screenshot(path=os.path.join(SALIDA, 'mostrador_cobrada.png'))
    ok(E("window.__T.S.sales.length") == n0 + 1 and E("window.__T.S.cash.length") == c0 + 1, 'quedó la venta y entró a la caja')
    A.click('.modal .btn.pri'); A.wait_for_timeout(300)
    nueva = A.locator('#ultventas .vrow.nueva')
    ok(nueva.count() == 1 and 'Cliente Prueba Mostrador' in nueva.inner_text() and 'Collar de cuero' in nueva.inner_text(), 'en «Últimas ventas» aparece primera y resaltada')
    A.locator('#ultventas').screenshot(path=os.path.join(SALIDA, 'mostrador_ultimas.png'))
    nueva.locator('[data-act=verventa]').click(); A.wait_for_timeout(300)
    ok('Collar de cuero' in A.inner_text('.modal'), '«Ver» abre el detalle de la venta')
    A.keyboard.press('Escape')

    # la vete puede apagarlo en Configuración → Veterinaria → Cobros y turnos
    E("location.hash='config'"); A.wait_for_timeout(300); A.click('[data-act=cfgtab][data-k=vet]'); A.wait_for_selector('form[data-form=cobrocfg]')
    ok(A.is_checked('form[data-form=cobrocfg] [name=libre]'), 'por defecto se puede cobrar un monto a mano')
    A.uncheck('form[data-form=cobrocfg] [name=libre]'); A.click('form[data-form=cobrocfg] .btn.pri'); A.wait_for_timeout(300)
    E("location.hash='mostrador'"); A.wait_for_timeout(300); A.fill('#ps', 'algo que no existe'); A.wait_for_timeout(300)
    ok(E("window.__T.S.settings.cobro.libre") is False and A.locator('[data-act=libre]').count() == 0, 'apagado, el mostrador ya no ofrece «Monto a mano»')
    A.fill('#ps', '')

    # comprobante: por defecto «Sin comprobante», la vete elige otro
    ok(A.input_value('#doc') == 'Sin comprobante', 'el comprobante viene en «Sin comprobante»')
    E("location.hash='config'"); A.wait_for_timeout(300); A.wait_for_selector('form[data-form=cobrocfg]')
    A.select_option('form[data-form=cobrocfg] [name=doc]', 'Factura C'); A.click('form[data-form=cobrocfg] .btn.pri'); A.wait_for_timeout(300)
    E("location.hash='mostrador'"); A.wait_for_timeout(300)
    ok(A.input_value('#doc') == 'Factura C', 'si la vete elige «Factura C», el mostrador viene con esa')
    A.select_option('#doc', 'Factura B'); E("window.__T.U.cart=[{k:'x:zz',name:'Prueba',price:100,qty:1}];window.__T.render()"); A.wait_for_timeout(200)
    A.click('[data-act=cobrar]'); A.wait_for_timeout(400); A.click('.modal .btn.pri'); A.wait_for_timeout(300)
    ok(E("window.__T.S.sales[window.__T.S.sales.length-1].doc").startswith('Factura B') and A.input_value('#doc') == 'Factura C', 'se puede cambiar en una venta y después vuelve al de la vete')

    # 4) caja: registrar ingreso
    E("location.hash='caja'"); A.wait_for_timeout(300)
    A.click('[data-act=ingreso]'); A.wait_for_selector('form[data-form=ingreso]')
    A.fill('form[data-form=ingreso] [name=concept]', 'Cambio para la caja'); A.fill('form[data-form=ingreso] [name=amount]', '5000')
    A.click('form[data-form=ingreso] .btn.pri'); A.wait_for_timeout(300)
    m = E("window.__T.S.cash[window.__T.S.cash.length-1]")
    ok(m['type'] == 'in' and m['amount'] == 5000 and m['concept'] == 'Cambio para la caja', 'la caja registra un ingreso a mano')
    ok('Cambio para la caja' in A.inner_text('table.tbl'), 'el ingreso se ve en los movimientos')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
