# Arma tests/_build/cloudtest.html: la misma app (index.html) pero con un Supabase FALSO
# (tests/mock.js) y un gancho window.__T para que las pruebas lean el estado.
# Nunca toca la base real. Uso (desde la raíz del repo): python tests/build.py
import os, re
from comun import con_gancho
AQUI = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(AQUI, '..', 'index.html'), encoding='utf8').read()
a = re.search(r"const CLOUD\s*=\s*\{\s*url:\s*'[^']*',\s*key:\s*'[^']*'\s*\}", s).group(0)
s = s.replace(a, "const CLOUD={url:'https://mock.supabase.co',key:'mock'}")
s = con_gancho(s, "window.__T={get S(){return S},U,save,render,get TODAY(){return TODAY},D,openFicha,CL,A,get P(){return P},clDirty,cloudPull};")
os.makedirs(os.path.join(AQUI, '_build'), exist_ok=True)
open(os.path.join(AQUI, '_build', 'cloudtest.html'), 'w', encoding='utf8').write(s)
print('ok: tests/_build/cloudtest.html')
