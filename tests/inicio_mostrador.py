# Cuadro y sección «Mostrador» en el inicio: viene prendido, lo ve quien cobra (permiso «venta», por ejemplo recepción), lleva al mostrador
# y a quien ya tenía sus cuadros guardados le aparece al lado de «Ventas de hoy».
# Uso: python tests/inicio_mostrador.py   (modo local, sin nube)
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, lanzar, con_gancho

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},get U(){return U},get P(){return P},render,prefsFromUser};")
html = os.path.join(SALIDA, 'inicio_mostrador.html')
open(html, 'w', encoding='utf8', newline='').write(src)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1400, 'height': 900})
    ctx.add_init_script("window.claude={}")
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('file:///' + html.replace('\\', '/')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    E = A.evaluate
    E("location.hash='inicio'"); A.wait_for_timeout(300)
    t = A.locator('.tile[data-id=mostrador]')
    ok(t.count() == 1, 'el administrador ve el cuadro «Mostrador»')
    deben = E("(()=>{const by={};for(const c of window.__T.S.charges.filter(x=>!x.paid))by[c.clientId]=(by[c.clientId]||0)+c.amount;return Object.values(by).filter(v=>v>0).length})()")
    ok(t.locator('.tn').inner_text().strip() == str(deben), f'muestra cuántos tienen algo para cobrar ({deben})')
    A.locator('.tiles').screenshot(path=os.path.join(SALIDA, 'inicio_mostrador.png'))
    sec = A.locator('#mostradorini')
    ok(sec.count() == 1 and sec.locator('[data-act=cobrarcli]').count() == deben, 'la sección «Mostrador» lista las cuentas para cobrar, con «Cobrar»')
    sec.screenshot(path=os.path.join(SALIDA, 'inicio_mostrador_seccion.png'))
    cid = sec.locator('[data-act=cobrarcli]').first.get_attribute('data-id')
    sec.locator('[data-act=cobrarcli]').first.click(); A.wait_for_timeout(500)
    ok(E("location.hash") == '#mostrador' and E("window.__T.U.saleClient") == cid and E("window.__T.U.cart.length") > 0, '«Cobrar» abre el mostrador con lo de ese cliente en el ticket')
    E("location.hash='inicio'"); A.wait_for_timeout(300)
    A.locator('.tile[data-id=mostrador]').click(); A.wait_for_timeout(300)
    ok(E("location.hash") == '#mostrador', 'tocar el cuadro lleva al mostrador')

    # caja: sin abrir no hay «Cerrar caja»; abierta, se cierra desde el inicio
    E("location.hash='inicio'"); A.wait_for_timeout(300)
    if E("!!(window.__T.S.cajaOpen[Object.keys(window.__T.S.cajaOpen)[0]]||{}).date") is False or A.locator('#mostradorini [data-act=cerrarcaja]').count() == 0:
        ok(A.locator('#mostradorini [data-act=cerrarcaja]').count() == 0, 'con la caja sin abrir no aparece «Cerrar caja»')
        A.locator('[data-act=abrircaja]').first.click(); A.wait_for_selector('form[data-form=abrircaja]')
        A.click('form[data-form=abrircaja] .btn.pri'); A.wait_for_timeout(300)
    ok(A.locator('#mostradorini [data-act=cerrarcaja]').count() == 1, 'con la caja abierta aparece «Cerrar caja» en la sección')
    A.locator('#mostradorini').screenshot(path=os.path.join(SALIDA, 'inicio_mostrador_caja.png'))
    A.click('#mostradorini [data-act=cerrarcaja]'); A.wait_for_selector('form[data-form=cerrarcaja]')
    A.click('form[data-form=cerrarcaja] .btn.pri'); A.wait_for_timeout(300)
    ok('Caja cerrada a las' in A.inner_text('#mostradorini') and A.locator('#mostradorini [data-act=cerrarcaja]').count() == 0, 'después de cerrarla dice «Caja cerrada a las …»')

    # preferencias guardadas de antes, sin el cuadro: aparece al lado de «Ventas de hoy»
    E("""(()=>{const u=window.__T.S.users.find(u=>u.id===window.__T.U.uid);u.prefs.tiles=u.prefs.tiles.filter(t=>t.id!=='mostrador');window.__T.prefsFromUser(u)})()""")
    ids = E("window.__T.P.tiles.map(t=>t.id)")
    ok('mostrador' in ids and ids[ids.index('mostrador') - 1] == 'ventas', f'a quien ya tenía sus cuadros le aparece después de «Ventas de hoy» ({ids[:8]})')

    # recepción (permisos del rol, sin cambios) lo ve
    E("""(()=>{const S=window.__T.S,U=window.__T.U;const u=S.users.find(u=>u.id===U.uid);delete u.perms;u.role='rec';location.hash='inicio';window.__T.render()})()""")
    A.wait_for_timeout(300)
    ok(A.locator('.tile[data-id=mostrador]').count() == 1 and A.locator('#mostradorini').count() == 1, 'recepción ve el cuadro y la sección')

    # un usuario sin permiso de cobrar no lo ve
    E("""(()=>{const S=window.__T.S,U=window.__T.U;const u=S.users.find(u=>u.id===U.uid);u.perms=['clin'];location.hash='inicio';window.__T.render()})()""")
    A.wait_for_timeout(300)
    ok(A.locator('.tile[data-id=mostrador]').count() == 0 and A.locator('#mostradorini').count() == 0 and A.locator('.tile').count() > 0, 'sin permiso de cobrar no aparecen')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
