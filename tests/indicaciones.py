# Indicaciones de internación: tipos (cada X h, dosis única, si hace falta, infusión continua, fluidoterapia, control),
# cálculo de cuánto dar y de gotas/min, cambiar, suspender y borrar. Modo local, datos de ejemplo. Uso: python tests/indicaciones.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import AQUI, SALIDA, url, lanzar, captura

src = open(os.path.join(AQUI, '..', 'index.html'), encoding='utf8').read()
boot = "if(cloudWanted())cloudBoot();else{if(!S.fx1)fixStudies(S);ensureLogins(S);dayClean(S);save();startApp()}"
assert src.count(boot) == 1, 'cambió el arranque de la app: actualizar tests/indicaciones.py'
src = src.replace(boot, boot + "\nwindow.__I={get S(){return S},U,render,pet,indCalc,indSlots,indTxt,epicrisisText,lateDoses,doseStats};")
open(os.path.join(SALIDA, 'indicaciones.html'), 'w', encoding='utf8').write(src)
PRE = "const T=window.__I,S=T.S,U=T.U,H=S.hosp.find(x=>x.id==='h1'),P=T.pet(H.petId);"

fallas = []
def ok(cond, txt):
    print(('OK   ' if cond else 'FALLA ') + txt)
    if not cond: fallas.append(txt)

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 950})
    ctx.add_init_script("window.claude={}")  # modo local
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    ev = lambda x: A.evaluate('(()=>{' + PRE + 'return (' + x + ')})()')
    A.goto(url(SALIDA, 'indicaciones.html')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    A.evaluate("window.__I.U.intTab='internacion';location.hash='internacion'"); A.wait_for_timeout(500)
    kg = ev("P.weight")
    ok(A.locator('#h-h1 .drug').count() == 4, 'las 4 indicaciones viejas de la demo se siguen viendo')

    def abrir():
        A.click('#h-h1 [data-act=indic]'); A.wait_for_timeout(250)
        return A.locator('#modal form.indf')
    def tipo(f, k):
        f.locator(f'.kch:has(input[value={k}])').click(); A.wait_for_timeout(100)
    def cuenta(): return ev("H.plan.length")

    # cada X horas, con concentración: calcula los mL
    f = abrir(); n0 = cuenta()
    ok(f.locator('.kch').count() == 6, 'la ventana tiene los 6 tipos')
    f.locator('[name=drug]').fill('Metoclopramida'); f.locator('[name=route]').select_option('SC')
    f.locator('[name=dn]').fill('0,5'); f.locator('[name=conc]:enabled').fill('5'); A.wait_for_timeout(100)
    calc = f.locator('.indcalc').inner_text()
    ml = round(0.5 * kg / 5, 2)
    ok(('%s mL' % f'{ml:g}'.replace('.', ',')) in calc, f'calcula los mL para {kg} kg: «{calc}»')
    f.locator('[name=every]').select_option('8'); f.locator('[name=days]').select_option('3')
    f.locator('button.pri').click(); A.wait_for_timeout(300)
    l = ev("H.plan[H.plan.length-1]")
    ok(cuenta() == n0 + 1 and l['k'] == 'int' and l['every'] == 8 and l['dn'] == '0.5' and l['until'], 'guardó «cada 8 h» con dosis y duración')

    # comprimidos: fracciones
    ok(A.evaluate("window.__I.indCalc({k:'int',dn:'5',du:'mg/kg',pres:'Comprimido',conc:'50'},15)").startswith('1 ½ comprimidos'), '15 kg × 5 mg/kg con comprimidos de 50 mg = 1 ½ comprimidos')

    # fluidoterapia: mL/h y gotas por minuto
    f = abrir(); tipo(f, 'flu')
    ok(f.locator('[name=dn]').is_hidden() and f.locator('[name=drip]').is_visible(), 'al elegir fluidoterapia cambian los campos')
    f.locator('[name=drug]').fill('Ringer lactato'); f.locator('[name=rate]:enabled').fill('5'); f.locator('[name=drip]').select_option('60')
    f.locator('[name=add]').fill('KCl 20 mEq/L'); f.locator('[name=chk]').select_option('4'); A.wait_for_timeout(100)
    calc = f.locator('.indcalc').inner_text()
    ok('gotas/min' in calc and 'microgotero' in calc, f'calcula el goteo: «{calc}»')
    captura(A, 'ind_fluidos.png')
    f.locator('button.pri').click(); A.wait_for_timeout(300)
    ok(ev("H.plan[H.plan.length-1].k") == 'flu', 'guardó la fluidoterapia')

    # infusión continua
    ok(A.evaluate("window.__I.indCalc({k:'cri',rate:'5',ru:'mcg/kg/h',conc:'0.05'},10)") == '1 mL/h', 'infusión: 5 mcg/kg/h, 10 kg, 0,05 mg/mL = 1 mL/h')
    f = abrir(); tipo(f, 'cri'); f.locator('[name=drug]').fill('Fentanilo'); f.locator('[name=rate]:enabled').fill('3'); f.locator('[name=ru]:enabled').select_option('mcg/kg/h'); f.locator('[name=conc]:enabled').fill('0,05')
    f.locator('button.pri').click(); A.wait_for_timeout(300)
    ok(ev("H.plan[H.plan.length-1].k") == 'cri', 'guardó la infusión continua')

    # si hace falta, con mínimo entre dosis
    f = abrir(); tipo(f, 'prn'); f.locator('[name=drug]').fill('Ondansetrón'); f.locator('[name=cond]').fill('vómitos'); f.locator('[name=minh]').select_option('8')
    f.locator('button.pri').click(); A.wait_for_timeout(300)
    prn = ev("H.plan[H.plan.length-1].id")
    A.click(f'#h-h1 [data-act=prngive][data-k="{prn}"]'); A.wait_for_timeout(300)
    ok(ev(f"Object.keys(H.given).filter(k=>k.startsWith('{prn}|')).length") == 1, '«Dar ahora» registra la dosis')
    A.click(f'#h-h1 [data-act=prngive][data-k="{prn}"]'); A.wait_for_timeout(300)
    ok('mínimo cada 8 h' in A.locator('#modal').inner_text(), 'avisa si no pasó el mínimo entre dosis')
    A.click('#modal [data-act=close]'); A.wait_for_timeout(200)

    # dosis única, ahora
    f = abrir(); tipo(f, 'once'); f.locator('[name=drug]').fill('Dexametasona'); f.locator('[data-indnow]').click(); f.locator('button.pri').click(); A.wait_for_timeout(300)
    una = ev("H.plan[H.plan.length-1]")
    ok(una['k'] == 'once' and len(ev(f"T.indSlots(H.plan[H.plan.length-1],'{una['start'][:10]}')")) == 1, 'dosis única: un solo horario')

    # control cada 4 h durante 1 día
    f = abrir(); tipo(f, 'ctl'); f.locator('[name=drug]').fill('Glucemia'); f.locator('[name=every]').select_option('4'); f.locator('[name=days]').select_option('1')
    f.locator('button.pri').click(); A.wait_for_timeout(300)
    c = ev("H.plan[H.plan.length-1]")
    tot = ev(f"[0,1].map(i=>{{const d=new Date('{c['start']}');d.setDate(d.getDate()+i);return T.indSlots(H.plan[H.plan.length-1],d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0')).length}}).reduce((a,b)=>a+b,0)")
    ok(c['k'] == 'ctl' and tot == 6, f'control cada 4 h por 1 día = 6 controles ({tot})')

    # cambiar una indicación vieja (Omeprazol): la anterior queda suspendida
    A.click('#h-h1 [data-act=indedit][data-k=l3]'); A.wait_for_timeout(300)
    f = A.locator('#modal form.indf')
    ok(f.locator('[name=drug]').input_value() == 'Omeprazol' and f.locator('[name=dn]').input_value() == '1' and f.locator('[name=route]').input_value() == 'IV' and f.locator('[name=every]').input_value() == '24' and f.locator('[name=note]').input_value() == '', 'cambiar: interpreta el texto viejo (1 mg/kg IV cada 24 h)')
    f.locator('[name=dn]').fill('1'); f.locator('[name=every]').select_option('12'); f.locator('button.pri').click(); A.wait_for_timeout(300)
    ok(ev("!!H.plan.find(x=>x.id==='l3').off") and ev("H.plan[H.plan.length-1].prev") == 'l3', 'la anterior quedó suspendida y la nueva apunta a ella')

    # suspender
    A.click('#h-h1 [data-act=indoff][data-k=l2]'); A.wait_for_timeout(250)
    A.fill('#modal [name=why]', 'Mejoró'); A.click('#modal button.pri'); A.wait_for_timeout(300)
    ok(ev("H.plan.find(x=>x.id==='l2').off.why") == 'Mejoró', 'suspender guarda el motivo')
    ok('Suspendida' in A.locator('#h-h1').inner_text(), 'en la hoja se ve «Suspendida»')

    # borrar: solo las que no tienen dosis dadas
    ok(A.locator('#h-h1 [data-act=inddel][data-k=l1]').count() == 0, 'no deja borrar una con dosis dadas')
    A.click(f'#h-h1 [data-act=inddel][data-k="{una["id"]}"]'); A.wait_for_timeout(250); A.click('#modal [data-act=inddelok]'); A.wait_for_timeout(300)
    ok(ev(f"!H.plan.find(x=>x.id==='{una['id']}')"), 'borrar quita la cargada por error')

    A.click('#h-h1 [data-act=indedit][data-k=l1]'); A.wait_for_timeout(300)
    f = A.locator('#modal form.indf')
    ok(f.locator('.kch input[value=flu]').is_checked() and f.locator('[name=rate]:enabled').input_value() == '60' and 'control de bolsa' in f.locator('[name=note]').input_value(), 'cambiar: «60 ml/h IV continuo» lo toma como fluidoterapia')
    A.click('#modal [data-act=close]'); A.wait_for_timeout(200)
    A.locator('#h-h1').scroll_into_view_if_needed(); A.locator('#h-h1').screenshot(path=os.path.join(SALIDA, 'ind_hoja.png'))
    epi = ev("T.epicrisisText(H,{})")
    ok('Fentanilo' in epi and 'suspendida' in epi and 'Ringer lactato' in epi, 'la epicrisis lista el tratamiento con las suspendidas')
    ok(ev("Array.isArray(T.lateDoses())"), 'el aviso de dosis atrasadas sigue andando')
    A.evaluate("location.hash='ficha/'+window.__I.S.hosp.find(x=>x.id==='h1').petId"); A.wait_for_timeout(400)
    b.close()

ok(not errs, 'sin errores de JavaScript ' + ('; '.join(errs) if errs else ''))
sys.exit(1 if fallas else 0)
