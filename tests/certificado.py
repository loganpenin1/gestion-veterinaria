# Certificado desde la ficha: plantillas por botones (Vacunación, Buena salud, Apto para viajar, Desparasitación, Libre),
# el comienzo ya escrito («Se deja constancia de que el paciente…») y el texto libre para seguirlo o cambiarlo.
# Sale en PDF con el membrete y la firma. Modo local, datos de ejemplo. Uso: python tests/certificado.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, SALIDA, url, lanzar, con_gancho, captura

src = con_gancho(open(os.path.join(RAIZ, 'index.html'), encoding='utf8').read(),
                 "window.__T={get S(){return S},openFicha,libreta,prod,evPdf,certDoc};")
html = os.path.join(SALIDA, 'certificado.html')
open(html, 'w', encoding='utf8', newline='').write(src)

fallas = []
def ok(cond, msg):
    print(('OK   ' if cond else 'FALLA ') + msg)
    if not cond: fallas.append(msg)

with sync_playwright() as p:
    b = lanzar(p)
    for ancho in (1300, 390):
        ctx = b.new_context(viewport={'width': ancho, 'height': 900})
        ctx.add_init_script("window.claude={}")  # modo local
        A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
        A.goto(url(html)); A.wait_for_timeout(1000)
        A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
        # una mascota con vacunas en la libreta
        pid, nombre, dueno = A.evaluate("""(()=>{const T=window.__T,S=T.S;
            const p=S.pets.find(p=>!p.dead&&T.libreta(p.id).some(x=>T.prod(x.prod).kind==='vacuna'))||S.pets[0];
            return [p.id,p.name,S.clients.find(c=>c.id===p.clientId).name]})()""")
        A.evaluate(f"window.__T.openFicha('{pid}')"); A.wait_for_timeout(500)
        A.click('.ibs [data-act=cert]'); A.wait_for_timeout(300)
        ov = A.locator('#ov.open')
        chips = [c.inner_text() for c in ov.locator('[data-act=certtpl]').all()]
        ok(chips == ['Vacunación', 'Buena salud', 'Apto para viajar', 'Desparasitación', 'Libre'], f'plantillas por botones: {chips} ({ancho} px)')
        txt = A.input_value('#modal [name=txt]')
        ok(txt.startswith(f'Se deja constancia de que el paciente {nombre},') and dueno in txt, 'el texto arranca con la base, el paciente y el dueño')
        ok('recibió las siguientes vacunas:' in txt and 'aplicada el' in txt, 'la plantilla de vacunación lista las vacunas de la libreta')
        ok(A.evaluate("document.activeElement===document.querySelector('#modal [name=txt]')"), 'el cursor queda en el texto, listo para seguir')
        captura(A, f'certificado_{ancho}.png')
        r = A.evaluate("(async()=>Array.from((await window.__T.evPdf(window.__T.certDoc())).bytes))()")
        open(os.path.join(SALIDA, f'certificado_vacunas_{ancho}.pdf'), 'wb').write(bytes(r))
        # otra plantilla
        ov.locator('[data-act=certtpl][data-k=salud]').click(); A.wait_for_timeout(200)
        ok(A.input_value('#modal [name=title]') == 'Certificado de buena salud' and 'clínicamente san' in A.input_value('#modal [name=txt]'),
           '«Buena salud» cambia el título y el texto')
        # modo libre: deja solo la base para escribir
        ov.locator('[data-act=certtpl][data-k=libre]').click(); A.wait_for_timeout(200)
        libre = A.input_value('#modal [name=txt]')
        ok(libre.endswith(', ') and libre.startswith('Se deja constancia'), '«Libre» deja solo la base para seguir escribiendo')
        # lo escrito a mano no se pierde con un solo toque
        A.fill('#modal [name=txt]', libre + 'concurrió a control y no presenta lesiones.')
        ov.locator('[data-act=certtpl][data-k=vac]').click(); A.wait_for_timeout(200)
        ok('no presenta lesiones' in A.input_value('#modal [name=txt]'), 'con texto propio, el primer toque en otra plantilla no lo borra')
        ov.locator('[data-act=certtpl][data-k=vac]').click(); A.wait_for_timeout(200)
        ok('recibió las siguientes vacunas' in A.input_value('#modal [name=txt]'), 'el segundo toque sí la reemplaza')
        A.fill('#modal [name=txt]', libre + 'concurrió a control y no presenta lesiones.')
        A.fill('#modal [name=title]', 'Certificado de control')
        # el PDF
        r = A.evaluate("""(async()=>{const r=await window.__T.evPdf(window.__T.certDoc());
            return [r.filename, r.pages, Array.from(r.bytes)]})()""")
        ok(r[0].startswith('certificado-de-control-') and r[0].endswith('.pdf') and r[1] == 1, f'arma el PDF: {r[0]}, {r[1]} página')
        open(os.path.join(SALIDA, f'certificado_{ancho}.pdf'), 'wb').write(bytes(r[2]))
        ok(ov.locator('[data-act=certpdf]').count() == 1 and ov.locator('[data-act=certprint]').count() == 1 and ov.locator('[data-act=copycert]').count() == 1,
           'botones Descargar PDF, Imprimir y Copiar texto')
        ok(not errs, f'sin errores de JavaScript ({ancho} px) ' + ('; '.join(errs) if errs else ''))
        ctx.close()
    b.close()
sys.exit(1 if fallas else 0)
