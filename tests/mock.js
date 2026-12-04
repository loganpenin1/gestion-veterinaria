// Supabase falso para las pruebas: tablas, filtros, tiempo real, almacenamiento, cuentas y la función «cuentas».
(()=>{try{if(!window.localStorage)return}catch(e){return}
const DBK='mockdb2',AK='mockauth',bc=new BroadcastChannel('mockrt'),subs=[];
const DOM='cuentas.example.com';
const SEED=()=>({registros:{},vets:{demo:{id:'demo',nombre:'Veterinaria Demo',activo:true}},
  auth:{'uid-admin':{id:'uid-admin',email:'admin@'+DOM,password:'soporte123',user_metadata:{login:'admin',nombre:'Administración'}},
        'uid-test':{id:'uid-test',email:'test@'+DOM,password:'prueba789',user_metadata:{login:'test',nombre:'Administración'}}},
  cuentas:{'uid-admin':{user_id:'uid-admin',login:'admin',nombre:'Administración'},'uid-test':{user_id:'uid-test',login:'test',nombre:'Administración'}},
  miembros:{'uid-test|demo':{user_id:'uid-test',vet_id:'demo',perfil_id:'u1',rol:'admin',activo:true}},
  soporte:{'uid-admin':{user_id:'uid-admin'}},soporte_log:{}});
const load=()=>{let d=null;try{d=JSON.parse(localStorage.getItem(DBK))}catch(e){}if(!d){d=SEED();store(d)}if(!d.sistema)d.sistema={mail:{clave:'mail',valor:{service:'s1',template:'t1',key:'k1',sender:'remitente@ejemplo.com',on:false}}};return d};
const store=d=>localStorage.setItem(DBK,JSON.stringify(d));
const KEYS={sistema:r=>r.clave,registros:r=>(r.vet_id||'demo')+'|'+r.col+'|'+r.id,vets:r=>r.id,cuentas:r=>r.user_id,miembros:r=>r.user_id+'|'+r.vet_id,soporte:r=>r.user_id,soporte_log:r=>r.id};
const emit=ev=>{bc.postMessage(ev);setTimeout(()=>subs.forEach(cb=>cb(ev)),5)};
bc.onmessage=e=>subs.forEach(cb=>cb(e.data));
// sesión: por defecto entra solo como «test» (admin de la vete demo), salvo que la prueba pida lo contrario
if(!localStorage.getItem(AK)&&!localStorage.getItem('mocknoauto'))localStorage.setItem(AK,JSON.stringify({user:{id:'uid-test',email:'test@'+DOM,user_metadata:{login:'test',nombre:'Administración'}}}));
const sess=()=>{try{return JSON.parse(localStorage.getItem(AK))}catch(e){return null}};
const pick=(r,cols)=>{if(!cols||cols==='*')return JSON.parse(JSON.stringify(r));const o={};cols.split(',').map(c=>c.trim()).forEach(c=>{const m=c.match(/^(\w+):(\w+)->>(\w+)$/);if(m){o[m[1]]=r[m[2]]&&r[m[2]][m[3]]!=null?String(r[m[2]][m[3]]):null;return}if(c in r)o[c]=JSON.parse(JSON.stringify(r[c]))});return o};
function q(table){const st={op:'select',cols:'*',filters:[],orders:[],range:null,lim:null,rows:null,vals:null,single:false,head:false,count:false};
  const b={select(c,o){if(st.op==='select'||st.op==='insert'){}st.sel=true;if(st.op==='select')st.op='select';st.cols=c||'*';if(o&&o.head)st.head=true;if(o&&o.count)st.count=true;return b},
    order(c,o){st.orders.push([c,o&&o.ascending===false?-1:1]);return b},range(a,z){st.range=[a,z];return b},limit(n){st.lim=n;return b},
    eq(c,v){st.filters.push(r=>r[c]===v);return b},gte(c,v){st.filters.push(r=>(r[c]||'')>=v);return b},in(c,vs){st.filters.push(r=>vs.includes(r[c]));return b},maybeSingle(){st.single=true;return b},single(){st.single=true;return b},
    upsert(rows){st.op='upsert';st.rows=[].concat(rows);return b},insert(rows){st.op='insert';st.rows=[].concat(rows);return b},update(v){st.op='update';st.vals=v;return b},delete(){st.op='delete';return b},
    then(res,rej){try{const d=load(),T=d[table]||(d[table]={}),K=KEYS[table]||(r=>r.id);let out={data:null,error:null};
      if(window.__mockFail||localStorage.getItem('mockfail')){out={data:null,error:{message:'sin red (simulado)'}};return Promise.resolve(out).then(res,rej)}
      if(st.op==='select'){let rows=Object.values(T).filter(r=>st.filters.every(f=>f(r)));rows.sort((a,b)=>{for(const[c,dir]of st.orders){if(a[c]<b[c])return -dir;if(a[c]>b[c])return dir}return 0});
        const total=rows.length;if(st.range)rows=rows.slice(st.range[0],st.range[1]+1);if(st.lim!=null)rows=rows.slice(0,st.lim);
        out.data=st.head?null:rows.map(r=>pick(r,st.cols));if(st.count)out.count=total;if(st.single)out.data=out.data?out.data[0]||null:null}
      else if(st.op==='upsert'||st.op==='insert'){for(const r0 of st.rows){const r=JSON.parse(JSON.stringify(r0));if(table==='registros'&&!r.vet_id)r.vet_id='demo';if(table==='vets'&&r.activo==null)r.activo=true;if(table==='soporte_log'){r.id=Date.now()+Math.random();r.user_id=(sess()||{user:{}}).user.id;r.fecha=new Date().toISOString()}
          const k=K(r),isNew=!T[k];if(st.op==='insert'&&!isNew){out.error={message:'duplicate key'};break}T[k]=r;if(table==='registros')emit({eventType:isNew?'INSERT':'UPDATE',new:r,old:{}})}store(d)}
      else if(st.op==='update'){for(const[k,r]of Object.entries(T))if(st.filters.every(f=>f(r)))Object.assign(r,st.vals);store(d)}
      else if(st.op==='delete'){for(const[k,r]of Object.entries(T))if(st.filters.every(f=>f(r))){delete T[k];if(table==='registros')emit({eventType:'DELETE',new:{},old:{vet_id:r.vet_id,col:r.col,id:r.id}})}store(d)}
      return Promise.resolve(out).then(res,rej)}catch(e){return Promise.reject(e).then(res,rej)}}};return b}
function fn(body){const d=load(),me=(sess()||{}).user;if(!me)return{status:401,body:{error:'La sesión venció'}};
  const vet=body.vet_id,sup=!!d.soporte[me.id],m=d.miembros[me.id+'|'+vet];if(!sup&&!(m&&m.activo&&m.rol==='admin'))return{status:403,body:{error:'No tenés permiso para administrar usuarios de esta veterinaria'}};
  if(/^vet_/.test(body.accion||'')){if(!sup)return{status:403,body:{error:'Solo soporte'}};if(body.accion!=='vet_restaurar'&&d.auth[me.id].password!==body.clave)return{status:401,body:{error:'La contraseña no es correcta'}};const v=d.vets[vet];if(!v)return{status:404,body:{error:'No existe esa veterinaria'}};
    if(body.accion==='vet_eliminar'){v.activo=false;v.eliminada=new Date().toISOString();store(d);return{status:200,body:{ok:true}}}
    if(body.accion==='vet_restaurar'){v.activo=true;v.eliminada=null;store(d);return{status:200,body:{ok:true}}}
    if(v.activo)return{status:400,body:{error:'Primero eliminala'}};for(const k of Object.keys(d.registros))if(d.registros[k].vet_id===vet)delete d.registros[k];let n=0;for(const[k,m]of Object.entries(d.miembros))if(m.vet_id===vet){delete d.miembros[k];if(!Object.values(d.miembros).some(x=>x.user_id===m.user_id)&&!d.soporte[m.user_id]){delete d.auth[m.user_id];delete d.cuentas[m.user_id];n++}}delete d.vets[vet];store(d);return{status:200,body:{ok:true,cuentas:n}}}
  const login=String(body.login||'').toLowerCase(),acc=Object.values(d.cuentas).find(c=>c.login===login);
  if(body.accion==='crear'){if(acc){if(!body.sumar)return{status:409,body:{error:'Ese usuario ya existe en el sistema',existe:true}};if(d.miembros[acc.user_id+'|'+vet])return{status:409,body:{error:'Ese usuario ya existe en esta veterinaria'}};d.miembros[acc.user_id+'|'+vet]={user_id:acc.user_id,vet_id:vet,perfil_id:body.perfil_id,rol:body.rol,activo:true};store(d);return{status:200,body:{user_id:acc.user_id,existente:true}}}
    if(body.sumar)return{status:404,body:{error:'No existe ese usuario en otra veterinaria'}};if(String(body.password||'').length<6)return{status:400,body:{error:'La contraseña tiene que tener al menos 6 caracteres'}};
    const id='uid-'+login;d.auth[id]={id,email:login+'@'+DOM,password:body.password,user_metadata:{login,nombre:body.nombre}};d.cuentas[id]={user_id:id,login,nombre:body.nombre};d.miembros[id+'|'+vet]={user_id:id,vet_id:vet,perfil_id:body.perfil_id,rol:body.rol,activo:true};store(d);return{status:200,body:{user_id:id,existente:false}}}
  if(!acc)return{status:404,body:{error:'No existe ese usuario'}};
  if(body.accion==='clave'){d.auth[acc.user_id].password=body.password;store(d);return{status:200,body:{ok:true}}}
  if(body.accion==='estado'){const mm=d.miembros[acc.user_id+'|'+vet];if(mm)mm.activo=!!body.activo;store(d);return{status:200,body:{ok:true}}}
  if(body.accion==='borrar'){if(acc.user_id===me.id)return{status:400,body:{error:'No te podés borrar a vos mismo'}};delete d.miembros[acc.user_id+'|'+vet];let cuenta=false;if(!Object.values(d.miembros).some(m=>m.user_id===acc.user_id)){delete d.auth[acc.user_id];delete d.cuentas[acc.user_id];cuenta=true}store(d);return{status:200,body:{ok:true,cuenta}}}
  if(body.accion==='rol'){const mm=d.miembros[acc.user_id+'|'+vet];if(mm)mm.rol=body.rol;store(d);return{status:200,body:{ok:true}}}
  return{status:400,body:{error:'Acción desconocida'}}}
window.__mockCalls=[];
window.supabase={createClient(){return{from:q,async rpc(name){if(name!=='uso_sistema')return{data:null,error:{message:'rpc'}};const d=load(),by={};for(const r of Object.values(d.registros)){const v=by[r.vet_id]||(by[r.vet_id]={vet_id:r.vet_id,filas:0,bytes:0,acciones30:0,mascotas:0,emails_mes:0,ultima:null});v.filas++;v.bytes+=JSON.stringify(r.data).length;if(r.col==='log')v.acciones30++;if(r.col==='pets')v.mascotas++;if(r.col==='messages'&&r.data.ch==='Email')v.emails_mes++;if(r.updated_at&&!/^soporte|^avisos$/.test(r.updated_by||'')&&(!v.ultima||r.updated_at>v.ultima))v.ultima=r.updated_at}
    return{data:{db_bytes:15e6,registros_bytes:2e6,archivos:{n:3,bytes:5e5},vets:Object.values(by)},error:null}},
  auth:{async getSession(){if(localStorage.getItem('mockfail'))return{data:{session:null},error:{name:'AuthRetryableFetchError',message:'Failed to fetch'}};const s=sess();return{data:{session:s?{user:s.user}:null},error:null}},
    async signInWithPassword({email,password}){const d=load(),u=Object.values(d.auth).find(x=>x.email===email&&x.password===password);if(!u)return{data:{user:null},error:{message:'Invalid login credentials'}};const s={user:{id:u.id,email:u.email,user_metadata:u.user_metadata}};localStorage.setItem(AK,JSON.stringify(s));localStorage.removeItem('mocknoauto');return{data:{user:s.user,session:s},error:null}},
    async signOut(){localStorage.removeItem(AK);localStorage.setItem('mocknoauto','1');return{error:null}},
    async updateUser(v){const s=sess(),d=load();if(!s)return{error:{message:'sin sesión'}};if(v.password)d.auth[s.user.id].password=v.password;store(d);return{data:{user:s.user},error:null}}},
  functions:{async invoke(name,{body}){window.__mockCalls.push([name,body]);if(name==='recupero'){const d=load();window.__mockRec=window.__mockRec||[];window.__mockRec.push(body);const TK='a'.repeat(48);
      if(body.accion==='pedir')return{data:{ok:true,msg:'generico'},error:null};
      const bad={data:null,error:{message:'Edge Function returned a non-2xx status code',context:{json:async()=>({error:'El link venció o ya se usó. Pedí uno nuevo.'})}}};
      if(body.token!==TK||localStorage.getItem('mockrecusado'))return bad;
      if(body.accion==='validar')return{data:{ok:true,login:'vet1'},error:null};
      if(body.accion==='restablecer'){const u=Object.values(d.auth).find(x=>x.email==='vet1@'+DOM);u.password=body.password;store(d);localStorage.setItem('mockrecusado','1');return{data:{ok:true,login:'vet1'},error:null}}}
    if(name==='avisos'){const r=window.__mockAvisos||{hoy:'x',vets:[{vet:body.vet_id,on:false,items:[{tipo:'turno',id:'a1',to:'ana@correo.com',pet:'Coco',client:'Ana Pérez',cuando:'2026-12-04 10:30',subject:'Recordatorio'},{tipo:'vencida',id:'v1',to:'ana@correo.com',pet:'Coco',client:'Ana Pérez',cuando:'2026-11-25',vacuna:'Séxtuple',subject:'R'}],skip:{sinEmail:2,otroDia:1},errores:[],enviados:body.enviar?2:0}]};return{data:r,error:null}}const r=fn(body);if(r.status>=300){return{data:null,error:{message:'Edge Function returned a non-2xx status code',context:{json:async()=>r.body}}}}return{data:r.body,error:null}}},
  channel(){const ch={on(t,f,cb){subs.push(pl=>{if(f&&f.filter){const[c,v]=f.filter.split('=eq.');const row=pl.new&&pl.new[c]!=null?pl.new:pl.old;if(row&&row[c]!=null&&row[c]!==v)return}cb(pl)});return ch},subscribe(cb){setTimeout(()=>cb&&cb('SUBSCRIBED'),10);return ch}};return ch},
  storage:{from(){return{async upload(p,blob){const fr=new FileReader();const u=await new Promise(r=>{fr.onload=()=>r(fr.result);fr.readAsDataURL(blob)});localStorage.setItem('mockfile:'+p,u);return{error:null}},
    async list(pre,o){o=o||{};const out=[];for(let i=0;i<localStorage.length;i++){const k=localStorage.key(i);if(k.startsWith('mockfile:'))out.push({name:k.slice(9)})}const off=o.offset||0;return{data:out.slice(off,off+(o.limit||100)),error:null}},
    async download(p){const u=localStorage.getItem('mockfile:'+p);if(!u)return{data:null,error:{message:'not found'}};return{data:await (await fetch(u)).blob(),error:null}}}}}}}};
})();
