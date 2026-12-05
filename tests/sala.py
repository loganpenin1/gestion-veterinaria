# Sala de espera desde la ficha y al crear un paciente: botón «Sala de espera» en la ficha (con la mascota ya elegida),
# «En sala» si ya espera (no la repite; el cartel muestra número, estado, Llamar/Atender y Sacar de la sala),
# con turno hoy ofrece «Llegó: pasar a la sala» y la opción «Pasar a la sala de espera» al cargar dueño nuevo o mascota nueva.
# También: si no se cargó el peso, la ficha muestra «—» (antes «0 g»).
# Uso: python tests/sala.py   (modo local, sin nube)
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, lanzar, con_gancho, captura

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},get U(){return U},openFicha,inQueue,ordHoy};")
html = os.path.join(SALIDA, 'sala.html')
open(html, 'w', encoding='utf8', newline='').write(src)
EN_SALA = "id => window.__T.inQueue().filter(q => q.petId === id).length"

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script("window.claude={}")
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto('file:///' + html.replace('\\', '/')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)

    # 1) Ficha de una mascota que no está esperando
    pid = A.evaluate("(()=>{const q=window.__T.inQueue().map(x=>x.petId);return window.__T.S.pets.find(p=>!p.dead&&!q.includes(p.id)&&!window.__T.ordHoy(p.id)&&!window.__T.S.hosp.some(h=>h.active&&h.petId===p.id)).id})()")
    nombre = A.evaluate(f"window.__T.S.pets.find(p=>p.id==='{pid}').name")
    A.evaluate(f"window.__T.openFicha('{pid}')"); A.wait_for_timeout(500)
    btn = A.locator('.ibs [data-act=sala]')
    hid = A.evaluate("(window.__T.S.hosp.find(h=>h.active)||{}).petId")
    if hid:
        A.evaluate(f"window.__T.openFicha('{hid}')"); A.wait_for_timeout(400)
        ok(btn.count() == 0, 'un internado no tiene el botón de sala de espera')
        A.evaluate(f"window.__T.openFicha('{pid}')"); A.wait_for_timeout(400)
    ok(btn.count() == 1 and 'Sala de espera' in btn.inner_text(), 'la ficha tiene el botón «Sala de espera»')
    captura(A, 'sala_ficha.png')
    btn.click(); A.wait_for_selector('form[data-form=sala]')
    ok('todavía no está en la sala de espera' in A.inner_text('#ov.open'), 'el cartel dice que todavía no está en la sala')
    ok(A.input_value('form[data-form=sala] [name=pet]') == pid, f'la ventana abre con {nombre} ya elegido')
    A.fill('form[data-form=sala] [name=reason]', 'Consulta'); A.click('form[data-form=sala] .btn.pri'); A.wait_for_timeout(400)
    ok(A.evaluate(f"({EN_SALA})('{pid}')") == 1, 'queda en la sala de espera')
    ok('En sala' in A.locator('.ibs [data-act=sala]').inner_text(), 'el botón pasa a decir «En sala»')
    A.click('.ibs [data-act=sala]'); A.wait_for_timeout(300)
    ok(A.locator('form[data-form=sala]').count() == 0 and A.evaluate(f"({EN_SALA})('{pid}')") == 1, 'tocarlo otra vez no lo agrega de nuevo')
    ov = A.locator('#ov.open'); txt = ov.inner_text() if ov.count() else ''
    nro = A.evaluate(f"window.__T.inQueue().find(q=>q.petId==='{pid}').n")
    ok('ya está en la sala de espera' in txt and str(nro) in txt and 'Consulta' in txt and 'Esperando' in txt,
       'si ya está, el cartel muestra número, motivo, quién lo atiende y estado')
    ok(ov.locator('[data-act=llamar]').count() == 1 and ov.locator('[data-act=qquitar]').count() == 1, 'con «Llamar» y «Sacar de la sala»')
    captura(A, 'sala_ya_esta.png')
    ov.locator('[data-act=llamar]').click(); A.wait_for_timeout(300)
    ok(A.locator('#ov.open').count() == 0 and A.evaluate(f"window.__T.inQueue().find(q=>q.petId==='{pid}').status") == 'llamado',
       '«Llamar» lo pasa a llamado y cierra el cartel')
    A.click('.ibs [data-act=sala]'); A.wait_for_timeout(300)
    ok('Llamado al consultorio' in A.inner_text('#ov.open') and A.locator('#ov.open [data-act=qatender]').count() == 1,
       'ya llamado: el cartel lo dice y ofrece «Atender»')
    A.click('#ov.open [data-act=qquitar]'); A.wait_for_timeout(300)
    ok(A.locator('#ov.open').count() == 0 and A.evaluate(f"({EN_SALA})('{pid}')") == 0, '«Sacar de la sala» lo saca y cierra el cartel')
    ok('Sala de espera' in A.locator('.ibs [data-act=sala]').inner_text(), 'el botón vuelve a decir «Sala de espera»')

    # 1b) Mascota con turno hoy que todavía no llegó: se pasa a la sala con su turno
    tp = A.evaluate("(()=>{const T=window.__T,q=T.inQueue().map(x=>x.petId);const p=T.S.pets.find(p=>!p.dead&&!q.includes(p.id)&&!T.S.hosp.some(h=>h.active&&h.petId===p.id)&&(T.ordHoy(p.id)||{}).ap);return p?p.id:''})()")
    if not tp:
        tp = pid
        A.evaluate(f"(()=>{{const T=window.__T,S=T.S,c=S.cols[0];S.appts.push({{id:'tsala',br:S.appts[0]&&S.appts[0].br,date:new Date().toISOString().slice(0,10),start:'23:30',dur:30,col:c.id,petId:'{tp}',type:'Control',status:'confirmado'}})}})()")
    ap = A.evaluate(f"window.__T.ordHoy('{tp}').ap.id")
    A.evaluate(f"window.__T.openFicha('{tp}')"); A.wait_for_timeout(400)
    A.click('.ibs [data-act=sala]'); A.wait_for_timeout(300)
    ok('Tiene turno hoy' in A.inner_text('#ov.open') and A.locator('#ov.open [data-act=st][data-s=sala]').count() == 1,
       'con turno hoy: el cartel muestra el turno y «Llegó: pasar a la sala»')
    captura(A, 'sala_con_turno.png')
    A.click('#ov.open [data-act=st][data-s=sala]'); A.wait_for_timeout(300)
    ok(A.evaluate(f"window.__T.inQueue().some(q=>q.petId==='{tp}'&&q.apptId==='{ap}')") and A.evaluate(f"window.__T.S.appts.find(x=>x.id==='{ap}').status") == 'sala',
       'queda en la sala unido a su turno (el turno pasa a «En sala»)')
    ban = A.locator('.ordban')
    ok(ban.count() == 1 and 'Turno de hoy' in ban.inner_text() and ban.locator('[data-act=ordatender]').count() == 1,
       'la ficha muestra el cartel verde del turno con «Atender turno»')
    if ban.locator('[data-act=ordatender]').count():
        ban.locator('[data-act=ordatender]').click(); A.wait_for_timeout(400)
        ok(ban.count() == 1 and 'Atendiendo' in ban.inner_text() and 'queda en este turno' in ban.inner_text()
           and ban.locator('[data-act=ordatender]').count() == 0, 'al atender, el cartel sigue y dice «Atendiendo · Turno de hoy»')
        ok(A.locator('form.composer').count() == 1, 'y se abre la evolución debajo')
        captura(A, 'sala_atendiendo.png')
        A.click('[data-act=cmpcancel]') if A.locator('[data-act=cmpcancel]').count() else None; A.wait_for_timeout(300)
        ok(ban.count() == 1 and 'Atendiendo' in ban.inner_text(), 'cerrar la evolución sin guardar no hace desaparecer el cartel')

    # 2) Dueño nuevo con «Pasar a la sala de espera»
    A.evaluate("location.hash='inicio'"); A.wait_for_timeout(300)
    A.click('[data-act=npac]'); A.click('[data-act=nuevo]'); A.wait_for_selector('form[data-form=nuevo]')
    f = 'form[data-form=nuevo] '
    ok(A.locator(f + '[name=tosala]').count() == 1, 'el alta de dueño nuevo tiene «Pasar a la sala de espera»')
    A.fill(f + '[name=name]', 'Prueba Sala'); A.fill(f + '[name=tel]', '11 0000-0000'); A.fill(f + '[name=pname]', 'Firulais')
    A.fill(f + '[name=birth]', '2024-01-01')
    A.check(f + '[name=tosala]')
    ok(not A.is_checked(f + '[name=startnow]'), 'marcarla destilda «Empezar la consulta ahora»')
    captura(A, 'sala_nuevo.png')
    A.click(f + '.btn.pri'); A.wait_for_selector('form[data-form=sala]', timeout=5000); A.wait_for_timeout(400)
    nid = A.evaluate("window.__T.S.pets.find(p=>p.name==='Firulais').id")
    ok(A.locator('form[data-form=sala]').count() == 1 and A.input_value('form[data-form=sala] [name=pet]') == nid,
       'al guardar se abre «Agregar a la sala» con Firulais elegido')
    ok(A.input_value('form[data-form=sala] [name=reason]') == 'Primera consulta', 'con motivo «Primera consulta»')
    captura(A, 'sala_nuevo_modal.png')
    A.click('form[data-form=sala] .btn.pri'); A.wait_for_timeout(400)
    ok(A.evaluate(f"({EN_SALA})('{nid}')") == 1 and A.evaluate("location.hash") == '#pacientes', 'Firulais queda en sala y se ve su ficha')
    peso = A.evaluate("[...document.querySelectorAll('.pdl div')].find(d=>d.querySelector('dt').textContent==='Peso').querySelector('dd').textContent")
    ok(peso == '—', f'sin peso cargado la ficha muestra «—» y no «0 g» ({peso})')

    # 3) Mascota nueva de un cliente que ya existe
    cid = A.evaluate(f"window.__T.S.pets.find(p=>p.id==='{nid}').clientId")
    A.evaluate(f"document.body.insertAdjacentHTML('beforeend','<button id=tp data-act=addpet data-id={cid}>x</button>')")
    A.click('#tp'); A.wait_for_selector('form[data-form=pet]')
    ok(A.locator('form[data-form=pet] [name=tosala]').count() == 1, 'agregar mascota también tiene la opción')
    A.fill('form[data-form=pet] [name=name]', 'Michi'); A.fill('form[data-form=pet] [name=birth]', '2023-05-05')
    A.check('form[data-form=pet] [name=tosala]'); A.click('form[data-form=pet] .btn.pri')
    A.wait_for_selector('form[data-form=sala]', timeout=5000); A.click('form[data-form=sala] .btn.pri'); A.wait_for_timeout(400)
    mid = A.evaluate("window.__T.S.pets.find(p=>p.name==='Michi').id")
    ok(A.evaluate(f"({EN_SALA})('{mid}')") == 1, 'Michi queda en la sala de espera')
    # editar datos no muestra la opción
    A.evaluate(f"window.__T.openFicha('{mid}')"); A.wait_for_timeout(400)
    A.click('.ibs [data-act=editpet]'); A.wait_for_selector('form[data-form=pet]')
    ok(A.locator('form[data-form=pet] [name=tosala]').count() == 0, 'al editar datos no aparece')
    A.evaluate("location.hash='inicio'"); A.wait_for_timeout(400)
    A.locator('#sala').screenshot(path=os.path.join(SALIDA, 'sala_inicio.png'))
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
