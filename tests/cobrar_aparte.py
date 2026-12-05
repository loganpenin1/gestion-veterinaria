# «Agregar para cobrar» al guardar una evolución sin turno: el cargo llega al mostrador (antes se perdía porque la
# ventana se cerraba antes de leer qué se elegía) y se puede escribir el precio a mano, salvo que la vete haya
# apagado «monto a mano» en Configuración (cobroCfg().libre): ahí se cobra el precio de la lista.
# Modo local, datos de ejemplo. Uso: python tests/cobrar_aparte.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, url, lanzar, con_gancho, captura

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},openFicha,ordHoy,pending};")
html = os.path.join(SALIDA, 'cobrar_aparte.html')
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
    # una mascota sin turno hoy, sin internar y con el dueño sin deudas
    pid, cid = A.evaluate("""(()=>{const T=window.__T,S=T.S;const p=S.pets.find(p=>!p.dead&&!T.ordHoy(p.id)
        &&!S.hosp.some(h=>h.active&&h.petId===p.id)&&!T.pending(p.clientId).length);return [p.id,p.clientId]})()""")
    pend = lambda: A.evaluate(f"window.__T.pending('{cid}').map(c=>[c.concept,c.amount])")

    def evolucion(texto):
        A.evaluate(f"window.__T.openFicha('{pid}')"); A.wait_for_timeout(400)
        A.click('[data-act=compose][data-k=evo]'); A.wait_for_timeout(300)
        A.fill('form.composer [name=note]', texto)
        A.click('form.composer .btn.pri'); A.wait_for_selector('#addcob')

    # 1) con el precio de la lista
    evolucion('Control sin novedades.')
    ok(A.input_value('#addcobp') == '25000', f'el precio arranca con el de la lista: {A.input_value("#addcobp")}')
    A.check('#addcob'); A.click('#modal [data-act=cmpok]:not([data-cobrar])'); A.wait_for_timeout(500)
    ok(pend() == [['Consulta · ' + A.evaluate(f"window.__T.S.pets.find(p=>p.id==='{pid}').name"), 25000]],
       f'«Agregar para cobrar» deja la consulta para cobrar: {pend()}')
    # se cobra (como en el mostrador) y se hace otra consulta el mismo día
    A.evaluate(f"window.__T.S.charges.filter(c=>c.clientId==='{cid}').forEach(c=>c.paid=true)")
    # 2) con precio escrito a mano, aunque ya haya otra consulta cobrada hoy
    evolucion('Volvió por la tarde.')
    A.select_option('#addcobsv', label=A.locator('#addcobsv option').nth(1).inner_text())
    ok(A.is_checked('#addcob') and A.input_value('#addcobp') == A.locator('#addcobsv option').nth(1).get_attribute('data-p'),
       'elegir otro servicio tilda «Agregar para cobrar» y trae su precio')
    A.select_option('#addcobsv', index=0)
    A.fill('#addcobp', '18.500')
    captura(A, 'cobrar_aparte.png')
    A.click('#modal [data-act=cmpok]:not([data-cobrar])'); A.wait_for_timeout(500)
    ok([x[1] for x in pend()] == [18500], f'con otra consulta ya cobrada, queda para cobrar con el precio escrito: {pend()}')
    # 3) en el mostrador
    A.evaluate("location.hash='mostrador'"); A.wait_for_timeout(500)
    ok('18.500' in A.inner_text('main'), 'el mostrador lo muestra para cobrar')
    # 4) sin tildar no se agrega nada
    A.evaluate(f"window.__T.S.charges.filter(c=>c.clientId==='{cid}').forEach(c=>c.paid=true)")
    evolucion('Sin cargo.')
    A.uncheck('#addcob'); A.click('#modal [data-act=cmpok]:not([data-cobrar])'); A.wait_for_timeout(500)
    ok(pend() == [], 'sin tildar no queda nada para cobrar')
    # 5) la vete apagó «monto a mano»: no hay campo de precio y se cobra el de la lista
    A.evaluate("(()=>{const S=window.__T.S;S.settings.cobro=Object.assign({},S.settings.cobro||{},{libre:false})})()")
    evolucion('Con monto a mano apagado.')
    ok(A.locator('#addcobp').count() == 0 and A.locator('#addcobsv').count() == 1,
       'con «monto a mano» apagado en la vete no aparece el campo de precio')
    A.check('#addcob'); A.click('#modal [data-act=cmpok]:not([data-cobrar])'); A.wait_for_timeout(500)
    ok([x[1] for x in pend()] == [25000], f'y se cobra el precio de la lista: {pend()}')
    b.close()
ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
