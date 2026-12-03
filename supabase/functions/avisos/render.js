// GENERADO por build.py a partir de index.html: no editar a mano.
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
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
const fmt=s=>new Date(s+'T12:00:00').toLocaleDateString('es-AR',{day:'numeric',month:'short',year:'numeric'});
const fmtS=s=>new Date(s+'T12:00:00').toLocaleDateString('es-AR',{day:'numeric',month:'short'});
const fechaLarga=d=>new Date(d+'T12:00:00').toLocaleDateString('es-AR',{weekday:'long',day:'numeric',month:'long'}).replace(',','');
const cuando=d=>d===TODAY?'hoy':d===D(1)?'mañana':'el '+new Date(d+'T12:00:00').toLocaleDateString('es-AR',{weekday:'long',day:'numeric',month:'numeric'}).replace(',','');
const initials=n=>String(n||'V').split(/\s+/).filter(w=>/^[A-Za-zÁÉÍÓÚÑ]/.test(w)&&!/^(de|la|el|y|del)$/i.test(w)).slice(0,2).map(w=>w[0].toUpperCase()).join('')||'V';
const MAIL_COLORS=['#5B3FD6','#0B7285','#2B8A3E','#C2255C','#D9480F','#343A40'];
const brand=()=>Object.assign({logo:'',logoUrl:'',sub:'',email:'',web:''},(S&&S.settings&&S.settings.brand)||{});
const brOf=br=>S.branches.find(b=>b.id===(br||'b1'))||S.branches[0]||{};
const mailFrom=()=>mailCfg().fromName||P.clinic||'Veterinaria';
function baseVars(c,br){const b=brOf(br);return{'dueño':((c&&c.name)||'').split(' ')[0],'veterinaria':mailFrom(),'dirección':b.addr||'','teléfono':b.tel||''}}
function apptVars(a){const p=pet(a.petId),c=client(p.clientId),col=S.cols.find(x=>x.id===a.col)||{name:''};return Object.assign(baseVars(c,a.br),{'mascota':p.name,'fecha':fechaLarga(a.date),'hora':a.start,'cuando':cuando(a.date),'tipo':a.type||'Turno','profesional':col.name||''})}
function vacVars(r){const p=pet(r.petId),c=client(p.clientId);return Object.assign(baseVars(c,p.br),{'mascota':p.name,'vacuna':prod(r.prod).name,'vence':`${r.days<0?'se le venció':'se le vence'} el ${fmt(r.next)}`})}
const TPL_VARS={'dueño':'Nombre del dueño','mascota':'Nombre de la mascota','fecha':'Fecha','hora':'Hora del turno','cuando':'hoy, mañana o el día','tipo':'Tipo de turno','profesional':'Profesional o agenda','estudio':'Nombre del estudio','texto':'Texto del informe o la evolución','vacuna':'Vacuna o antiparasitario','vence':'Cuándo vence o venció','veterinaria':'Nombre de la veterinaria','dirección':'Dirección de la sucursal','teléfono':'Teléfono de la sucursal'};
const TV_TURNO=['dueño','mascota','cuando','fecha','hora','tipo','profesional','veterinaria','dirección','teléfono'];
const TPL_DEF={
  turno:{name:'Recordatorio de turno',when:'Agenda → Recordar turno',vars:TV_TURNO,subject:'Recordatorio: turno de {mascota} {cuando} a las {hora}',body:'Hola {dueño}:\n\nTe recordamos el turno de {mascota} para {cuando} a las {hora}.\n\n• {tipo} · {profesional}\n• {veterinaria}, {dirección}\n\nSi no pueden venir, respondé este mensaje y lo reprogramamos.\n\n¡Gracias!\n{veterinaria}'},
  confirm:{name:'Confirmación de turno',when:'Al dar un turno con «Avisar al dueño» tildado',vars:TV_TURNO,subject:'Turno confirmado: {mascota}, {fecha} a las {hora}',body:'Hola {dueño}:\n\nQuedó agendado el turno de {mascota}:\n\n• {fecha} a las {hora}\n• {tipo} · {profesional}\n• {veterinaria}, {dirección}\n\nSi necesitás cambiarlo, respondé este mensaje.\n\n¡Los esperamos!\n{veterinaria}'},
  informe:{name:'Informe de estudio',when:'Estudio → ⋯ → Compartir con el dueño',vars:['dueño','mascota','estudio','fecha','profesional','texto','veterinaria','teléfono'],subject:'Informe de {estudio} de {mascota}',body:'Hola {dueño}:\n\nTe compartimos el informe de {estudio} de {mascota} del {fecha}.\n\n{texto}\n\nCualquier duda, escribinos.\n{veterinaria}'},
  consulta:{name:'Resumen de consulta',when:'Evolución → ⋯ → Compartir con el dueño',vars:['dueño','mascota','fecha','profesional','texto','veterinaria','teléfono'],subject:'Resumen de la consulta de {mascota}',body:'Hola {dueño}:\n\nTe compartimos el resumen de la consulta de {mascota} del {fecha} con {profesional}.\n\n{texto}\n\nCualquier duda, escribinos.\n{veterinaria}'},
  vacuna:{name:'Vacuna o desparasitación por vencer',when:'Recordatorios → WhatsApp o Email',vars:['dueño','mascota','vacuna','vence','veterinaria','dirección','teléfono'],subject:'Recordatorio: {vacuna} de {mascota}',body:'Hola {dueño}:\n\nTe escribimos para recordarte que a {mascota} {vence}:\n\n• {vacuna}\n\n¿Querés que te demos un turno? Respondé este mensaje y lo coordinamos.\n\n{veterinaria}'},
  libre:{name:'Mensaje libre',when:'Ficha del cliente → Mensaje',vars:['dueño','veterinaria','dirección','teléfono'],subject:'Mensaje de {veterinaria}',body:'Hola {dueño}:\n\n\n\nSaludos,\n{veterinaria}'}};
const tplGet=k=>Object.assign({},TPL_DEF[k],((S.settings.tpl||{})[k])||{});
const tplFill=(str,vars)=>String(str||'').replace(/\{([a-záéíóúñü]+)\}/gi,(m,k)=>{const v=vars[k.toLowerCase()];return v==null?m:String(v)});
const tplClean=x=>x.replace(/\(\s*\)/g,'').replace(/•[ \t]*·[ \t]*/g,'• ').replace(/[ \t]*·[ \t]*(?=\n|$)/g,'').replace(/[ \t]+,/g,',').replace(/,[ \t]*(?=\n|$)/g,'').replace(/,[ \t]*\./g,'.').replace(/^[ \t]*•[ \t]*$/gm,'').replace(/[ \t]{2,}/g,' ').replace(/[ \t]+\./g,'.').replace(/[ \t]+$/gm,'').replace(/\n{3,}/g,'\n\n').trim();
function tplRender(k,vars){const t=tplGet(k);return{subject:tplClean(tplFill(t.subject,vars)).replace(/\s*\n\s*/g,' '),body:k==='libre'?tplFill(t.body,vars).trim():tplClean(tplFill(t.body,vars))}}
function emailHTML(body,o){o=o||{};const st=S.settings.mailStyle||{},ac=/^#[0-9a-f]{6}$/i.test(st.accent||'')?st.accent:MAIL_COLORS[0],b=brOf(o.br),name=mailFrom();
  const inl=x=>esc(x).replace(/\*\*(.+?)\*\*/g,'<b>$1</b>').replace(/(https?:\/\/[^\s<]+)/g,`<a href="$1" style="color:${ac}">$1</a>`);
  const blocks=String(body||'').split(/\n{2,}/).map(par=>{const ls=par.split('\n').filter(l=>l.trim()!=='');if(!ls.length)return'';if(ls.every(l=>/^\s*[•\-]\s/.test(l)))return `<ul style="margin:0 0 16px;padding-left:20px">${ls.map(l=>`<li style="margin:0 0 4px">${inl(l.replace(/^\s*[•\-]\s*/,''))}</li>`).join('')}</ul>`;return `<p style="margin:0 0 16px">${ls.map(inl).join('<br>')}</p>`}).join('');
  const btns=(o.links||[]).map(l=>`<a href="${esc(l.url)}" style="display:inline-block;background:${ac};color:#ffffff;text-decoration:none;padding:11px 18px;border-radius:10px;font-weight:bold;margin:0 8px 8px 0">${esc(l.label)}</a>`).join('');
  return `<div style="background:#f3f1ec;padding:24px 12px;font-family:Arial,Helvetica,sans-serif"><table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="max-width:560px;margin:0 auto;background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid #e6e1d8;border-collapse:separate"><tr><td style="background:${ac};padding:16px 22px;color:#ffffff;font-size:18px;font-weight:bold">${brand().logoUrl?`<img src="${esc(brand().logoUrl)}" alt="" height="34" style="height:34px;max-width:120px;vertical-align:middle;margin-right:10px;background:#ffffff;border-radius:8px;padding:3px">`:`<span style="display:inline-block;width:34px;height:34px;line-height:34px;text-align:center;border-radius:50%;background:rgba(255,255,255,.22);margin-right:10px;font-size:14px;vertical-align:middle">${esc(initials(name))}</span>`}<span style="vertical-align:middle">${esc(name)}</span></td></tr><tr><td style="padding:26px 24px 12px;color:#222222;font-size:15px;line-height:1.6">${blocks}${btns?`<div style="margin:2px 0 14px">${btns}</div>`:''}</td></tr><tr><td style="padding:14px 24px 18px;background:#faf8f4;color:#777777;font-size:12.5px;line-height:1.5;border-top:1px solid #eee9e1">${[esc(name),b.addr?esc(b.addr):'',b.tel?'Tel. '+esc(b.tel):''].filter(Boolean).join(' · ')}<br>${esc(st.footer||'Podés responder este email directamente.')}<br><span style="font-size:11px;color:#aaaaaa">Enviado con VetHub</span></td></tr></table></div>`}
  return{tplRender,apptVars,vacVars,emailHTML,mailFrom,brand,D,diff,pet,client,prod};
}
