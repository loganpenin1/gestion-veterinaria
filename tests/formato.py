# Deja index.html en renglones cortos con Prettier (solo cambia la forma de escribir, no lo que hace el programa).
# Formatea el CSS de <style> y el JS del <script> principal; el HTML de en medio queda como está.
#   python tests/formato.py            # reacomoda index.html
#   python tests/formato.py --revisar  # solo avisa si hay partes sin reacomodar (sale con error)
# Necesita Node y Prettier. Por defecto los busca en E:\Claude\Node y E:\Claude\node-tools
# (se cambian con las variables NODE y PRETTIER).
import os, sys, subprocess, tempfile
AQUI = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(AQUI, '..', 'index.html')
NODE = os.environ.get('NODE', r'E:\Claude\Node\node.exe')
PRETTIER = os.environ.get('PRETTIER', r'E:\Claude\node-tools\node_modules\prettier\bin\prettier.cjs')
OPC = ['--print-width', '100', '--single-quote', '--arrow-parens', 'avoid', '--trailing-comma', 'none',
       '--embedded-language-formatting', 'off', '--quote-props', 'preserve', '--end-of-line', 'lf']

def prettier(codigo, parser):
    with tempfile.TemporaryDirectory() as d:
        f = os.path.join(d, 'x.' + ('css' if parser == 'css' else 'js'))
        open(f, 'w', encoding='utf8', newline='').write(codigo)
        r = subprocess.run([NODE, PRETTIER, *OPC, '--parser', parser, f], capture_output=True, text=True, encoding='utf8')
        if r.returncode:
            sys.exit('Prettier no pudo leer el ' + parser + ':\n' + r.stderr[:2000])
        return r.stdout

def partes(s):
    """Devuelve (antes, css, medio, js, despues). El JS es el contenido del bloque { ... } del script principal."""
    a = s.index('<style>\n') + len('<style>\n'); b = s.index('</style>', a)
    c = s.index('<script>\n{\n', b) + len('<script>\n{\n'); d = s.rindex('\n}\n</script>')
    return s[:a], s[a:b], s[b:c], s[c:d + 1], s[d + 1:]

def formatear(s):
    antes, css, medio, js, despues = partes(s)
    return antes + prettier(css, 'css') + medio + prettier(js, 'babel') + despues

if __name__ == '__main__':
    s = open(HTML, encoding='utf8', newline='').read()
    nuevo = formatear(s)
    if '--revisar' in sys.argv:
        if nuevo != s:
            sys.exit('index.html tiene partes sin reacomodar: correr python tests/formato.py')
        print('ok: index.html ya está en renglones cortos')
    else:
        open(HTML, 'w', encoding='utf8', newline='').write(nuevo)
        print('ok: index.html reacomodado', s.count('\n'), '->', nuevo.count('\n'), 'renglones')
