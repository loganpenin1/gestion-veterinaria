# Prueba rápida en modo local (sin nube): entra como admin/admin y recorre las pantallas principales.
# Falla si aparece cualquier error de JavaScript. Uso: python tests/smoke_local.py
import sys, os
from playwright.sync_api import sync_playwright
from comun import RAIZ, url, lanzar, captura

with sync_playwright() as p:
    b = lanzar(p)
    ctx = b.new_context(viewport={'width': 1300, 'height': 900})
    ctx.add_init_script("window.claude={}")  # fuerza el modo local (sin Supabase)
    A = ctx.new_page(); errs = []; A.on('pageerror', lambda e: errs.append(str(e)))
    A.goto(url(RAIZ, 'index.html')); A.wait_for_timeout(1000)
    A.fill('#login [name=u]', 'admin'); A.fill('#login [name=p]', 'admin'); A.click('#login .lgbtn'); A.wait_for_timeout(800)
    assert A.locator('#login').count() == 0, 'no pudo entrar'
    for v in ['inicio', 'agenda', 'avisos', 'clientes', 'ventas', 'config']:
        A.evaluate(f"location.hash='{v}'"); A.wait_for_timeout(350)
        captura(A, f'local_{v}.png')
    b.close()
print('errores JS:', errs or 'ninguno')
sys.exit(1 if errs else 0)
