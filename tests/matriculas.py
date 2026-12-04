# Matrícula nacional y provincial: el administrador edita los datos de otra persona, cada uno los suyos en su perfil,
# se guardan sin puntos y la firma sale «MN 152.152 · MP 4.321». Modo local, datos de ejemplo. Uso: python tests/matriculas.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import AQUI, SALIDA, url, lanzar, captura

# copia de la app con un gancho para leer el estado desde la prueba (igual que tests/build.py)
src = open(os.path.join(AQUI, '..', 'index.html'), encoding='utf8').read()
boot = "if(cloudWanted())cloudBoot();else{if(!S.fx1)fixStudies(S);ensureLogins(S);dayClean(S);save();startApp()}"
assert src.count(boot) == 1, 'cambió el arranque de la app: actualizar tests/matriculas.py'
src = src.replace(boot, boot + "\nwindow.__M={get S(){return S},U,save,render,ME,mySig,permsOf,canClin};")
open(os.path.join(SALIDA, 'matriculas.html'), 'w', encoding='utf8').write(src)
PRE = "const T=window.__M,S=T.S,U=T.U,save=T.save,render=T.render,ME=T.ME,mySig=T.mySig,permsOf=T.permsOf,canClin=T.canClin;"

fallas = []
def ok(cond, txt):
    print(('OK   ' if cond else 'FALLA ') + txt)
    if not cond: fallas.append(txt)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script("window.claude={}")  # modo local
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda x: A.evaluate('(()=>{' + PRE + 'return (' + x + ')})()')
    A.goto(url(SALIDA, 'matriculas.html')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)

    # otra persona que atiende, con una matrícula cargada a la antigua
    uid = ev("(()=>{const u=S.users.find(x=>x.id!==ME().id&&permsOf(x).includes('clin'));u.mat='M.P. 999';delete u.mn;delete u.mp;save();return u.id})()")
    ev("(U.cfgTab='usr',location.hash='config')"); A.wait_for_timeout(400); ev("render()"); A.wait_for_timeout(300)
    A.click(f'[data-act=uname][data-id="{uid}"]'); A.wait_for_timeout(300)
    m = A.locator('form[data-form=uname]')
    ok(m.locator('[name=mn]').count() == 1 and m.locator('[name=mp]').count() == 1, 'la ventana del admin tiene MN y MP')
    ok(m.locator('[name=tel]').count() == 1 and m.locator('[name=esp]').count() == 1, 'la ventana del admin tiene teléfono y aclaración')
    ok('M.P. 999' in m.inner_text(), 'muestra la matrícula vieja para pasarla')
    ok(ev(f"mySig(S.users.find(x=>x.id==='{uid}')).mat") == 'M.P. 999', 'mientras tanto la firma sigue con la vieja')
    m.locator('[name=mn]').fill('152152'); m.locator('[name=mp]').fill('4.321'); m.locator('[name=tel]').fill('11 4444-1111')
    m.locator('[name=esp]').click(); A.wait_for_timeout(100)
    ok(m.locator('[name=mn]').input_value() == '152.152', 'al salir del campo pone los puntos (152152 → 152.152)')
    captura(A, 'matricula_admin.png')
    m.locator('button.pri').click(); A.wait_for_timeout(300)
    u = ev(f"(()=>{{const u=S.users.find(x=>x.id==='{uid}');return {{mn:u.mn,mp:u.mp,tel:u.tel,mat:u.mat||null,sig:mySig(u).mat}}}})()")
    ok(u['mn'] == '152152' and u['mp'] == '4321', f"se guardan sin puntos: {u['mn']} / {u['mp']}")
    ok(u['tel'] == '11 4444-1111', 'guardó el teléfono')
    ok(u['mat'] is None, 'se borró la matrícula vieja')
    ok(u['sig'] == 'MN 152.152 · MP 4.321', f"firma: {u['sig']}")

    # solo provincial, y vacías no son obligatorias
    A.click(f'[data-act=uname][data-id="{uid}"]'); A.wait_for_timeout(300)
    m = A.locator('form[data-form=uname]'); m.locator('[name=mn]').fill(''); m.locator('[name=mp]').fill('MP 12 345'); m.locator('button.pri').click(); A.wait_for_timeout(300)
    ok(ev(f"mySig(S.users.find(x=>x.id==='{uid}')).mat") == 'MP 12.345', 'con una sola matrícula sale solo esa')
    A.click(f'[data-act=uname][data-id="{uid}"]'); A.wait_for_timeout(300)
    m = A.locator('form[data-form=uname]'); m.locator('[name=mp]').fill(''); m.locator('button.pri').click(); A.wait_for_timeout(300)
    ok(A.locator('form[data-form=uname]').count() == 0, 'se puede guardar sin matrícula')
    ok(ev(f"mySig(S.users.find(x=>x.id==='{uid}')).mat") == '', 'sin matrícula la firma no muestra nada')

    # mi perfil y mi firma
    ev("(U.cfgTab='perfil',render())"); A.wait_for_timeout(400)
    if ev("canClin()"):
        f = A.locator('form[data-form=perfil]')
        f.locator('[name=mn]').fill('98.765'); f.locator('[name=mp]').fill('1234'); f.locator('button.pri').click(); A.wait_for_timeout(400)
        ok(ev("mySig(ME()).mat") == 'MN 98.765 · MP 1.234', 'mi perfil: firma con MN y MP')
        ok('MN 98.765 · MP 1.234' in A.locator('.pfsig').inner_text(), 'la vista previa de «Mi firma» muestra MN y MP')
        A.locator('form[data-form=firma] button.pri').click(); A.wait_for_timeout(300)
        ok(ev("mySig(ME()).mat") == 'MN 98.765 · MP 1.234', 'guardar la firma no pisa la matrícula')
        A.locator('.pfsig').scroll_into_view_if_needed(); captura(A, 'matricula_perfil.png')
    else:
        print('(el admin del modo local no atiende pacientes: no se prueba Mi perfil)')
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
