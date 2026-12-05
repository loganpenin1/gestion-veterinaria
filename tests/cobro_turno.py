# Cobro por turno (0.19.0): seña opcional, «Cobrar» en el turno, estado de pago, cartel verde en la ficha,
# evolución unida al turno sin cobrar dos veces, evolución suelta sin cobro, seña a favor si no viene
# y venta suelta en el mostrador que deja el turno pagado.
# Uso: python tests/cobro_turno.py   (modo local, sin nube; entra como admin, que atiende y cobra)
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, lanzar, con_gancho, captura

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},get U(){return U},openFicha,ordHoy,ordPago,ordDe,saldo,render};")
html = os.path.join(SALIDA, 'cobro_turno.html')
open(html, 'w', encoding='utf8', newline='').write(src)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script("window.claude={}")
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('file:///' + html.replace('\\', '/')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    E = A.evaluate
    hoy = E("window.__T.S.appts.length && new Date().toISOString().slice(0,10)")
    hoy = E("(()=>{const d=new Date();return d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')})()")
    # cuatro dueños con su mascota, inventados para la prueba
    libres = E("""(()=>{const S=window.__T.S,ids=[];for(let i=1;i<=4;i++){const c='tc'+i,p='tp'+i;
      S.clients.push({id:c,name:'Dueño Prueba '+i,tel:'11 0000-000'+i,dni:'',email:'',since:'2026-01-01'});
      S.pets.push({id:p,clientId:c,name:'Mascota'+i,sp:'Perro',breed:'Mestizo',sex:'Macho',birth:'2020-01-01',weight:10,alerts:[]});ids.push(p)}return ids})()""")
    P1, P2, P3, P4 = libres[:4]
    def boton(act, **data):
        attrs = ' '.join(f'data-{k}="{v}"' for k, v in data.items())
        E(f"""document.body.insertAdjacentHTML('beforeend','<button id=tb data-act={act} {attrs}>x</button>')""")
        A.click('#tb'); E("document.getElementById('tb')&&document.getElementById('tb').remove()")
    def dar_turno(pid, hora, tipo, sena=None):
        boton('newappt', pet=pid, date=hoy, time=hora)
        A.wait_for_selector('form[data-form=turno]')
        A.fill('form[data-form=turno] [name=type]', tipo); E('document.activeElement.blur()'); A.wait_for_timeout(200)
        A.fill('form[data-form=turno] [name=start]', hora)
        if sena:
            A.check('form[data-form=turno] [name=sena]'); A.fill('form[data-form=turno] [name=senaamt]', str(sena))
        A.click('form[data-form=turno] .mf .btn.pri'); A.wait_for_timeout(400)
        return E(f"window.__T.S.appts.filter(a=>a.petId==='{pid}'&&a.date==='{hoy}').pop()")
    def pago(pid):
        return E(f"(()=>{{const o=window.__T.ordHoy('{pid}');return o?window.__T.ordPago(o)[2]:null}})()")

    # 1) Configuración: activar seña
    E("location.hash='config'"); A.wait_for_timeout(300)
    A.click('[data-act=cfgtab][data-k=vet]'); A.wait_for_selector('form[data-form=cobrocfg]')
    A.check('form[data-form=cobrocfg] [name=sena]'); A.fill('form[data-form=cobrocfg] [name=senaMonto]', '5000')
    A.click('form[data-form=cobrocfg] .btn.pri'); A.wait_for_timeout(300)
    ok(E("window.__T.S.settings.cobro.sena===true && window.__T.S.settings.cobro.senaMonto===5000"), 'configuración: seña activada con monto sugerido')

    # 2) Turno con seña
    boton('newappt', pet=P1, date=hoy, time='23:00'); A.wait_for_selector('form[data-form=turno]')
    A.fill('form[data-form=turno] [name=type]', 'Consulta'); A.wait_for_timeout(200)
    ok('Se cobra: Consulta' in A.inner_text('#tprice'), f"el turno muestra qué se cobra ({A.inner_text('#tprice')})")
    ok(A.input_value('form[data-form=turno] [name=senaamt]') == '5000', 'la seña viene con el monto sugerido')
    captura(A, 'cobro_turno_nuevo.png')
    E('document.activeElement.blur()'); A.wait_for_timeout(200); A.click('form[data-form=turno] .mf .btn.pri'); A.wait_for_timeout(300)
    ok(E(f"window.__T.S.appts.filter(a=>a.petId==='{P1}').pop().sena===undefined"), 'sin tildar «Cobrar seña» no se cobra seña')
    E(f"window.__T.S.appts=window.__T.S.appts.filter(a=>!(a.petId==='{P1}'&&a.date==='{hoy}'))")
    ap1 = dar_turno(P1, '23:00', 'Consulta', sena=5000)
    caja = E("window.__T.S.cash[window.__T.S.cash.length-1]")
    ok(ap1['sena']['amt'] == 5000 and caja['amount'] == 5000 and caja['type'] == 'in', 'la seña queda en el turno y entra a la caja')
    ok(pago(P1) == 'sena', 'estado: Seña')

    # 3) Ficha: cartel verde
    E(f"window.__T.openFicha('{P1}')"); A.wait_for_timeout(400)
    ban = A.locator('.ordban')
    ok(ban.count() == 1 and 'Turno de hoy · 23:00' in ban.inner_text() and 'Seña' in ban.inner_text(), 'la ficha muestra el cartel del turno con la seña')
    captura(A, 'cobro_cartel_sena.png')

    # 4) Cobrar antes de la atención: va al mostrador con la seña descontada
    A.click('.ordban [data-act=cobrarord]'); A.wait_for_timeout(500)
    precio = E("window.__T.S.services.find(s=>s.name==='Consulta').price")
    linea = E("window.__T.U.cart.map(l=>l.price*l.qty)")
    ok(E("location.hash") == '#mostrador' and linea == [precio - 5000], f'el mostrador tiene la consulta con la seña descontada ({linea})')
    A.click('[data-act=cobrar]'); A.click('form[data-form=cobrok] .btn.pri'); A.wait_for_timeout(400); A.keyboard.press('Escape')
    ok(pago(P1) == 'pagado', 'estado: Pagado')

    # 5) Agenda: el turno pagado tiene la marca $
    E("location.hash='agenda'"); A.wait_for_timeout(300)
    E(f"window.__T.U.agDate='{hoy}';window.__T.render()"); A.wait_for_timeout(300)
    ok(A.locator(f'.appt[data-id="{ap1["id"]}"] .pgk.ok').count() == 1, 'en la agenda el turno pagado lleva la marca $')

    # 6) El veterinario entra directo a la ficha, sin tocar «Atender», y evoluciona
    E(f"window.__T.openFicha('{P1}')"); A.wait_for_timeout(400)
    ok('Pagado' in A.inner_text('.ordban') and A.locator('.ordban [data-act=cobrarord]').count() == 0, 'el cartel dice Pagado y ya no ofrece cobrar')
    A.click('[data-act=compose][data-k=evo]'); A.wait_for_selector('form[data-form=evonew]')
    A.fill('form[data-form=evonew] [name=note]', 'Control general, todo bien.')
    A.click('form[data-form=evonew] .mf .btn.pri'); A.wait_for_selector('#asturno')
    ok(A.is_checked('#asturno') and 'ya está pagado' in A.inner_text('#modal'), 'al guardar pregunta si corresponde al turno (tildado) y avisa que ya está pagado')
    captura(A, 'cobro_confirmar_pagado.png')
    n0 = E("window.__T.S.charges.filter(c=>!c.paid).length")
    A.click('#modal [data-act=cmpok]:not([data-cobrar])'); A.wait_for_timeout(500)
    ok(E(f"window.__T.S.appts.find(a=>a.id==='{ap1['id']}').status") == 'atendido', 'el turno queda atendido')
    ok(E("window.__T.S.charges.filter(c=>!c.paid).length") == n0, 'no se vuelve a cobrar la consulta')
    ok(A.locator('.ordban').count() == 0, 'el cartel desaparece')

    # 7) Evolución suelta (sin turno): no genera cobro salvo que se tilde
    A.click('[data-act=compose][data-k=evo]'); A.wait_for_selector('form[data-form=evonew]')
    A.fill('form[data-form=evonew] [name=note]', 'Llamó el dueño, sigue bien.')
    A.click('form[data-form=evonew] .mf .btn.pri'); A.wait_for_selector('#addcob')
    ok(not A.is_checked('#addcob'), '«Agregar para cobrar» viene destildado en una evolución suelta')
    A.click('#modal [data-act=cmpok]:not([data-cobrar])'); A.wait_for_timeout(500)
    ok(E("window.__T.S.charges.filter(c=>!c.paid).length") == n0, 'la evolución suelta no genera cobro')

    # 8) Turno sin cobrar: «Atender turno» desde el cartel, y queda para cobrar en el mostrador
    ap2 = dar_turno(P2, '22:30', 'Consulta')
    E(f"window.__T.openFicha('{P2}')"); A.wait_for_timeout(400)
    ok('Sin cobrar' in A.inner_text('.ordban'), 'turno sin cobrar: el cartel lo dice')
    A.click('.ordban [data-act=ordatender]'); A.wait_for_selector('form[data-form=evonew]')
    ok(A.input_value('form[data-form=evonew] [name=motivo]') == 'Consulta', '«Atender turno» abre la evolución con el motivo del turno')
    A.fill('form[data-form=evonew] [name=note]', 'Consulta por control.')
    A.click('form[data-form=evonew] .mf .btn.pri'); A.wait_for_selector('#modal [data-act=cmpok]')
    ok('Queda para cobrar en el mostrador' in A.inner_text('#modal'), 'la confirmación avisa que queda para cobrar')
    A.click('#modal [data-act=cmpok]:not([data-cobrar])'); A.wait_for_timeout(500)
    ch = E(f"window.__T.S.charges.filter(c=>c.ord==='a:{ap2['id']}')")
    ok(len(ch) == 1 and not ch[0]['paid'] and ch[0]['amount'] == precio, 'queda un solo cargo pendiente por la consulta')
    ok(E(f"window.__T.S.appts.find(a=>a.id==='{ap2['id']}').status") == 'atendido', 'y el turno queda atendido')

    # 9) Seña a favor si no viene
    ap3 = dar_turno(P3, '21:30', 'Consulta', sena=5000)
    cli3 = E(f"window.__T.S.pets.find(p=>p.id==='{P3}').clientId")
    s0 = E(f"window.__T.saldo('{cli3}')")
    boton('st', id=ap3['id'], s='ausente'); A.wait_for_timeout(300)
    ok(E(f"window.__T.saldo('{cli3}')") == s0 - 5000, 'si no viene, la seña queda a favor en su cuenta')
    boton('st', id=ap3['id'], s='confirmado'); A.wait_for_timeout(300)
    ok(E(f"window.__T.saldo('{cli3}')") == s0, 'si se corrige el estado, el saldo a favor se quita')

    # 10) Sala de espera: estado y «Cobrar»; venta suelta en el mostrador que paga el turno
    ap4 = dar_turno(P4, '20:30', 'Baño y corte')
    boton('st', id=ap4['id'], s='sala'); A.wait_for_timeout(300)
    E("location.hash='inicio'"); A.wait_for_timeout(400)
    fila = A.locator('#sala .q', has_text=E(f"window.__T.S.pets.find(p=>p.id==='{P4}').name"))
    ok(fila.count() >= 1 and 'Sin cobrar' in fila.first.inner_text() and fila.first.locator('[data-act=cobrarord]').count() == 1, 'en la sala se ve «Sin cobrar» y el botón Cobrar')
    A.locator('#sala').screenshot(path=os.path.join(SALIDA, 'cobro_sala.png'))
    cli4 = E(f"window.__T.S.pets.find(p=>p.id==='{P4}').clientId")
    sid = E("window.__T.S.services.find(s=>s.name==='Baño y corte').id")
    E(f"(()=>{{const U=window.__T.U;U.saleClient='{cli4}';U.cart=[{{k:'s:{sid}',name:'Baño y corte',price:28000,qty:1}}];U.pay='Efectivo'}})()")
    E("location.hash='mostrador'"); A.wait_for_timeout(300); E("window.__T.render()"); A.wait_for_timeout(200)
    A.click('[data-act=cobrar]'); A.click('form[data-form=cobrok] .btn.pri'); A.wait_for_timeout(400); A.keyboard.press('Escape')
    ok(pago(P4) == 'pagado', 'vender el mismo servicio suelto en el mostrador deja el turno pagado')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
