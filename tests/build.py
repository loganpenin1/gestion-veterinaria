# Arma tests/_build/cloudtest.html: la misma app (index.html) pero con un Supabase FALSO
# (tests/mock.js) y un gancho window.__T para que las pruebas lean el estado.
# Nunca toca la base real. Uso (desde la raíz del repo): python tests/build.py
import os, re
AQUI = os.path.dirname(os.path.abspath(__file__))
s = open(os.path.join(AQUI, '..', 'index.html'), encoding='utf8').read()
a = re.search(r"const CLOUD=\{url:'[^']*',key:'[^']*'\}", s).group(0)
s = s.replace(a, "const CLOUD={url:'https://mock.supabase.co',key:'mock'}")
boot = "if(cloudWanted())cloudBoot();else{if(!S.fx1)fixStudies(S);ensureLogins(S);dayClean(S);save();startApp()}"
assert s.count(boot) == 1, 'cambió el arranque de la app: actualizar tests/build.py'
s = s.replace(boot, boot + "\nwindow.__T={get S(){return S},U,save,render,get TODAY(){return TODAY},D,openFicha,CL,A,get P(){return P},clDirty,cloudPull};")
os.makedirs(os.path.join(AQUI, '_build'), exist_ok=True)
open(os.path.join(AQUI, '_build', 'cloudtest.html'), 'w', encoding='utf8').write(s)
print('ok: tests/_build/cloudtest.html')
