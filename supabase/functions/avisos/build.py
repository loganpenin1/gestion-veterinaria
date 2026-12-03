# Genera render.js copiando de index.html las mismas funciones que arman los mensajes,
# para que el email automático sea idéntico al que se manda a mano desde el sistema.
# Uso (desde la raíz del repo): python3 supabase/functions/avisos/build.py
# Hay que correrlo y volver a publicar la función cada vez que cambien las plantillas o el diseño del email.
import sys,re,os
AQUI=os.path.dirname(os.path.abspath(__file__))
SRC=sys.argv[1] if len(sys.argv)>1 else os.path.join(AQUI,'..','..','..','index.html')
OUT=sys.argv[2] if len(sys.argv)>2 else os.path.join(AQUI,'render.js')
lines=open(SRC,encoding='utf8').read().split('\n')
NAMES=['esc','fmt','fmtS','fechaLarga','cuando','initials','MAIL_COLORS','brand','brOf','mailFrom','baseVars','apptVars','vacVars',
       'TPL_VARS','TV_TURNO','TPL_DEF','tplGet','tplFill','tplClean','tplRender','emailHTML']
def grab(name):
    pat=re.compile(r'^(const|function) '+re.escape(name)+r'\b')
    idx=[i for i,l in enumerate(lines) if pat.match(l)]
    assert len(idx)==1,(name,idx)
    i=idx[0];out=[lines[i]];j=i+1
    while j<len(lines) and (lines[j].startswith(' ') or lines[j].startswith('\t')):out.append(lines[j]);j+=1
    code='\n'.join(out)
    # una línea puede traer otra definición pegada después: cortar en el primer «;\nconst»/«}\nconst» no aplica; validar
    return code
parts=[grab(n) for n in NAMES]
js='''// GENERADO por build.py a partir de index.html: no editar a mano.
export function renderer(S,TODAY){
  const pad=n=>String(n).padStart(2,'0');
  const iso=d=>`${d.getFullYear()}-${pad(d.getMonth()+1)}-${pad(d.getDate())}`;
  function addDays(s,n){const d=new Date(s+'T12:00:00');d.setDate(d.getDate()+n);return iso(d)}
  const D=n=>addDays(TODAY,n);
  const diff=(a,b)=>Math.round((Date.parse(a+'T12:00:00')-Date.parse(b+'T12:00:00'))/864e5);
  const P={clinic:(S.settings&&S.settings.clinic)||'Veterinaria'};
  const mailCfg=()=>Object.assign({},(S.settings&&S.settings.mail)||{});
  const pet=id=>(S.pets||[]).find(p=>p.id===id);
  const client=id=>(S.clients||[]).find(c=>c.id===id);
  const prod=id=>(S.products||[]).find(p=>p.id===id)||{name:'Vacuna'};
'''+'\n'.join(parts)+'''
  return{tplRender,apptVars,vacVars,emailHTML,mailFrom,brand,D,diff,pet,client,prod};
}
'''
open(OUT,'w',encoding='utf8').write(js);print('render.js',len(js),'bytes')
