# Precios especiales (0.20.0) y promociones con fecha (0.22.0): grupos de clientes con descuento (en todo o por categoría), descuento o precio
# a mano en un renglón del ticket, descuento o recargo de todo el ticket y recargo por medio de pago.
# Uso: python tests/precios.py   (modo local, sin nube)
import sys, os, math
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, lanzar, con_gancho, captura

fallas = []
rd = lambda x: math.floor(x + 0.5)  # redondeo como en JavaScript (Python redondea 2,5 a 2)
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},get U(){return U},get TODAY(){return TODAY},render};")
html = os.path.join(SALIDA, 'precios.html')
open(html, 'w', encoding='utf8', newline='').write(src)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script("window.claude={}")
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('file:///' + html.replace('\\', '/')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    E = A.evaluate
    E("""(()=>{const S=window.__T.S;S.clients.push({id:'pc1',name:'Protectora Patitas',tel:'11 0000-0001',dni:'',email:'',since:'2026-01-01'})})()""")
    prod = E("(()=>{const p=window.__T.S.products.find(p=>!p.off&&p.price>=1000&&p.stock>5);return {id:p.id,price:p.price,cat:p.cat,name:p.name}})()")
    consulta = E("window.__T.S.services.find(s=>s.name==='Consulta')")

    # 1) Configuración: grupo y recargo
    E("location.hash='config'"); A.wait_for_timeout(300)
    A.click('[data-act=cfgtab][data-k=vet]'); A.wait_for_selector('[data-act=grupoed]')
    A.click('[data-act=grupoed]'); A.wait_for_selector('form[data-form=grupo]')
    A.fill('form[data-form=grupo] [name=name]', 'Protectora'); A.fill('form[data-form=grupo] [name=pct]', '15')
    A.click('form[data-form=grupo] .btn.pri'); A.wait_for_timeout(300)
    g = E("window.__T.S.settings.precios.grupos[0]")
    ok(g['name'] == 'Protectora' and g['pct'] == 15 and g['cats'] == [], 'se crea el grupo «Protectora» −15% en todo')
    A.fill('form[data-form=recargos] [name=r1]', '10')
    lbl = A.inner_text('form[data-form=recargos] label:nth-of-type(2)')
    A.click('form[data-form=recargos] .btn.pri'); A.wait_for_timeout(300)
    pago_rec = lbl.split(' (')[0].strip()
    ok(E(f"window.__T.S.settings.precios.rec[{repr(pago_rec)}]") == 10, f'recargo del 10% para «{pago_rec}»')
    A.locator('section:has(h2:text-is("Precios especiales y recargos"))').screenshot(path=os.path.join(SALIDA, 'precios_config.png'))

    # 2) Cliente con grupo
    E("""document.body.insertAdjacentHTML('beforeend','<button id=tb data-act=editcli data-id=pc1>x</button>')"""); A.click('#tb')
    A.wait_for_selector('form[data-form=editcli] [name=grupo]')
    A.select_option('form[data-form=editcli] [name=grupo]', g['id']); A.click('form[data-form=editcli] .btn.pri'); A.wait_for_timeout(300)
    ok(E("window.__T.S.clients.find(c=>c.id==='pc1').grupo") == g['id'], 'al cliente se le elige el grupo en «Editar datos»')

    # 3) Ticket con el cliente: se aplica solo
    def ticket(cart, pay='Efectivo', cli='pc1'):
        E(f"(()=>{{const U=window.__T.U;U.saleClient={repr(cli)};U.cart={cart};U.pay={repr(pay)};U.cartAdj=null}})()")
        E("location.hash='mostrador'"); A.wait_for_timeout(250); E("window.__T.render()"); A.wait_for_timeout(200)
    cart = f"[{{k:'p:{prod['id']}',name:{repr(prod['name'])},price:{prod['price']},qty:2}},{{k:'s:{consulta['id']}',name:'Consulta',price:{consulta['price']},qty:1}}]"
    ticket(cart)
    precios = E("window.__T.U.cart.map(l=>l.price)")
    esp = [rd(prod['price'] * 0.85), rd(consulta['price'] * 0.85)]
    ok(precios == esp, f'el grupo baja 15% todo el ticket ({precios} = {esp})')
    ok(A.locator('.lnp.on s').count() == 2 and 'Precio especial: Protectora' in A.inner_text('.pos'), 'se ve el precio de lista tachado y el aviso del precio especial')

    # 4) Precio a mano en un renglón
    A.click(f'[data-act=lnprecio][data-k="p:{prod["id"]}"]'); A.wait_for_selector('form[data-form=lnprecio]')
    A.fill('form[data-form=lnprecio] [name=fix]', '1.000'); A.fill('form[data-form=lnprecio] [name=why]', 'Redondeo')
    A.click('form[data-form=lnprecio] .btn.pri'); A.wait_for_timeout(300)
    ok(E(f"window.__T.U.cart.find(l=>l.k==='p:{prod['id']}').price") == 1000, 'precio final a mano ($1.000) gana sobre el del grupo')

    # 5) Descuento de todo el ticket y recargo del medio de pago
    A.click('[data-act=cartadj]'); A.wait_for_selector('form[data-form=cartadj]')
    A.fill('form[data-form=cartadj] [name=pct]', '10'); A.click('form[data-form=cartadj] .btn.pri'); A.wait_for_timeout(300)
    A.select_option('#pay', pago_rec); A.wait_for_timeout(300)
    sub = 1000 * 2 + esp[1]
    desc = rd(sub * 0.10); base = sub - desc; rec = rd(base * 0.10); tot = base + rec
    ok(f'Cobrar' in A.inner_text('[data-act=cobrar]') and E("window.__T.U.cart.length") == 2, 'el ticket sigue con los dos renglones')
    captura(A, 'precios_ticket.png')
    A.locator('section.panel:has(h2:text-is("Ticket"))').screenshot(path=os.path.join(SALIDA, 'precios_ticket_panel.png'))
    n0 = E("window.__T.S.sales.length")
    A.click('[data-act=cobrar]'); A.click('form[data-form=cobrok] .btn.pri'); A.wait_for_timeout(400)
    s = E("window.__T.S.sales[window.__T.S.sales.length-1]")
    ok(E("window.__T.S.sales.length") == n0 + 1 and s['total'] == tot, f'total cobrado: subtotal {sub} − 10% + recargo 10% = {tot} ({s["total"]})')
    ok(len(s.get('adj', [])) == 2 and s['items'][0].get('base') == prod['price'], 'la venta guarda los descuentos y el precio de lista')
    ok(E("window.__T.S.cash[window.__T.S.cash.length-1].amount") == tot, 'a la caja entra el total con descuentos y recargo')
    A.keyboard.press('Escape')

    # 6) Grupo solo en Servicios: el producto va a precio de lista
    E("location.hash='config'"); A.wait_for_timeout(300)
    A.click(f'[data-act=grupoed][data-id="{g["id"]}"]'); A.wait_for_selector('form[data-form=grupo]')
    A.uncheck('form[data-form=grupo] [name=todo]'); A.check('form[data-form=grupo] [name="cat_Servicios"]')
    A.click('form[data-form=grupo] .btn.pri'); A.wait_for_timeout(300)
    ticket(cart)
    precios = E("window.__T.U.cart.map(l=>l.price)")
    ok(precios == [prod['price'], esp[1]], f'con el grupo solo en Servicios, el producto va a precio de lista ({precios})')

    # 7) Sin cliente no hay descuento; quitar el cambio vuelve al precio de lista
    ticket(cart, cli='')
    ok(E("window.__T.U.cart.map(l=>l.price)") == [prod['price'], consulta['price']], 'consumidor final: precios de lista')
    A.click(f'[data-act=lnprecio][data-k="p:{prod["id"]}"]'); A.wait_for_selector('form[data-form=lnprecio]')
    A.fill('form[data-form=lnprecio] [name=pct]', '20'); A.click('form[data-form=lnprecio] .btn.pri'); A.wait_for_timeout(300)
    ok(E(f"window.__T.U.cart.find(l=>l.k==='p:{prod['id']}').price") == rd(prod['price'] * 0.8), 'descuento del 20% a mano')
    A.click(f'[data-act=lnprecio][data-k="p:{prod["id"]}"]'); A.wait_for_selector('[data-act=lnprecioq]')
    A.click('[data-act=lnprecioq]'); A.wait_for_timeout(300)
    ok(E(f"window.__T.U.cart.find(l=>l.k==='p:{prod['id']}').price") == prod['price'], '«Quitar el cambio» vuelve al precio de lista')

    # 8) Cuenta corriente: el descuento del ticket queda en la cuenta
    ticket(cart, pay='Cuenta corriente')
    A.click('[data-act=cartadj]'); A.wait_for_selector('form[data-form=cartadj]')
    A.fill('form[data-form=cartadj] [name=amt]', '500'); A.click('form[data-form=cartadj] .btn.pri'); A.wait_for_timeout(300)
    A.click('[data-act=cobrar]'); A.click('form[data-form=cobrok] .btn.pri'); A.wait_for_timeout(400); A.keyboard.press('Escape')
    deuda = E("window.__T.S.charges.filter(c=>c.clientId==='pc1'&&!c.paid).reduce((t,c)=>t+c.amount,0)")
    ok(deuda == prod['price'] * 2 + esp[1] - 500, f'a cuenta corriente queda lo cobrado menos el descuento ({deuda})')

    # 9) Promociones con fecha, desde la lista de productos
    hoy = E("window.__T.TODAY")
    manana = E("(()=>{const d=new Date(window.__T.TODAY+'T12:00');d.setDate(d.getDate()+1);return d.toISOString().slice(0,10)})()")
    def promo(k, name, pct='', fix='', desde=None, hasta=''):
        E("location.hash='stock'"); A.wait_for_timeout(250)
        A.click('[data-act=promos]'); A.wait_for_selector('.modal [data-act=promoed]')
        A.click('.modal [data-act=promoed]:not([data-id])'); A.wait_for_selector('form[data-form=promo]')
        F = 'form[data-form=promo] '
        A.fill(F + '[name=name]', name); A.select_option(F + '[name=k]', k)
        A.fill(F + '[name=pct]', pct); A.fill(F + '[name=fix]', fix)
        A.fill(F + '[name=desde]', desde or hoy); A.fill(F + '[name=hasta]', hasta)
        if name == 'Mes de la vacunación': A.locator('.modal').screenshot(path=os.path.join(SALIDA, 'precios_promo_form.png'))
        A.click(F + '.btn.pri'); A.wait_for_timeout(300)
    promo('p:' + prod['id'], 'Mes de la vacunación', pct='20', hasta=manana)
    ok(len(E("window.__T.S.settings.precios.promos")) == 1, 'se crea la promoción desde «Productos y stock»')
    E("location.hash='stock'"); A.wait_for_timeout(250)
    ok(A.locator(f'.promotag').count() >= 1 and 'Promo −20%' in A.inner_text('.promotag >> nth=0'), 'en la lista de productos se ve la etiqueta «Promo −20%»')
    A.locator('table.tbl tr:has(.promotag)').first.screenshot(path=os.path.join(SALIDA, 'precios_promo_lista.png'))
    ticket(cart, cli='')
    l0 = E("window.__T.U.cart[0]")
    ok(l0['price'] == rd(prod['price'] * 0.8) and l0['desc']['txt'] == 'Promo Mes de la vacunación', f'la promoción se aplica sola en el ticket ({l0["price"]})')
    ok('<s>' in A.inner_html(f'#catalog [data-k="p:{prod["id"]}"]'), 'en el buscador del mostrador se ve el precio de promoción')
    A.locator('section.panel:has(h2:text-is("Ticket"))').screenshot(path=os.path.join(SALIDA, 'precios_promo_ticket.png'))

    # grupo del cliente (15% en Servicios) contra promo 10% en todos los servicios: gana el más bajo, no se suman
    promo('cat:Servicios', 'Servicios de verano', pct='10')
    ticket(cart)
    ok(E("window.__T.U.cart[1].price") == esp[1] and 'Protectora' in E("window.__T.U.cart[1].desc.txt"), 'grupo 15% gana a promo 10%: no se suman')
    promo(f"s:{consulta['id']}", 'Consulta a precio fijo', fix='10.000')
    ticket(cart)
    ok(E("window.__T.U.cart[1].price") == 10000 and 'precio fijo' in E("window.__T.U.cart[1].desc.txt"), 'promo de precio final más bajo gana al grupo')

    # programada (empieza mañana) no se aplica; precio final en una categoría no se acepta
    E("window.__T.S.settings.precios.promos=[]")
    promo('p:' + prod['id'], 'Desde mañana', pct='50', desde=manana)
    ticket(cart, cli='')
    ok(E("window.__T.U.cart[0].price") == prod['price'], 'una promoción que empieza mañana todavía no se aplica')
    promo('cat:Servicios', 'Mal cargada', fix='5000')
    ok(len(E("window.__T.S.settings.precios.promos")) == 1, 'precio final para una categoría entera no se guarda')
    A.keyboard.press('Escape')
    E("location.hash='config'"); A.wait_for_timeout(300); A.click('[data-act=cfgtab][data-k=vet]'); A.wait_for_timeout(300)
    ok('Programada' in A.inner_text('section:has(#promos)'), 'en Configuración la promoción figura como «Programada»')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
