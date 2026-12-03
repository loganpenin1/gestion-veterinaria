// Recordatorios automáticos por email (turnos del día siguiente, vacunas por vencer y vencidas).
// La llama todos los días el programador de la base (pg_cron) con una clave propia; también la puede
// llamar un administrador de la veterinaria para ver qué saldría (sin mandar nada) y soporte para mandar ya.
import { createClient } from "npm:@supabase/supabase-js@2";
import { marcas, plan } from "./plan.js";

declare const EdgeRuntime: { waitUntil(p: Promise<unknown>): void };
const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const CLAVE_ENV = Deno.env.get("AVISOS_KEY") || ""; // si no está, se usa la guardada en config_privada (solo la lee el servidor)
const PRIV = Deno.env.get("EMAILJS_PRIVATE_KEY") || ""; // opcional: si está cargada, va como accessToken
const TZ = "America/Argentina/Buenos_Aires";
const TOPE_CORRIDA = 100; // EmailJS acepta 1 envío por segundo: así cada corrida termina en menos de 2 minutos
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type, x-avisos-key",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const J = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
const hoyAR = () => new Intl.DateTimeFormat("en-CA", { timeZone: TZ, year: "numeric", month: "2-digit", day: "2-digit" }).format(new Date());
const horaAR = () => new Intl.DateTimeFormat("es-AR", { timeZone: TZ, hour: "2-digit", minute: "2-digit", hour12: false }).format(new Date());
const dormir = (ms: number) => new Promise((r) => setTimeout(r, ms));
const nid = () => "au" + crypto.randomUUID().replace(/-/g, "").slice(0, 14);
// deno-lint-ignore no-explicit-any
type Any = any;

const COLS = ["_meta", "appts", "pets", "clients", "apps", "products", "branches", "cols"];
async function cargar(adm: Any, vet: string) {
  const st: Any = {};
  for (let from = 0; ; from += 1000) {
    const { data, error } = await adm.from("registros").select("col,id,data").eq("vet_id", vet).in("col", COLS)
      .order("col").order("pos").order("id").range(from, from + 999);
    if (error) throw error;
    for (const r of data) { if (r.col === "_meta") st[r.id] = r.data; else (st[r.col] ||= []).push(r.data); }
    if (data.length < 1000) break;
  }
  return st;
}

async function mandar(m: Any, S: Any, x: Any) {
  const mc = (S.settings && S.settings.mail) || {}, br = (S.settings && S.settings.brand) || {};
  const from = mc.fromName || (S.settings && S.settings.clinic) || "Veterinaria", reply = mc.replyTo || br.email || "";
  try {
    const r = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ service_id: m.service, template_id: m.template, user_id: m.key, ...(PRIV ? { accessToken: PRIV } : {}),
        template_params: { to_email: x.to, subject: x.subject, message: x.text, message_html: x.html, from_name: from, reply_to: reply,
          title: x.subject, name: from, email: reply, time: new Date().toLocaleString("es-AR", { timeZone: TZ }) } }),
    });
    if (r.ok) return { ok: true };
    return { ok: false, status: r.status, err: (await r.text()).slice(0, 240) || "HTTP " + r.status };
  } catch (e) { return { ok: false, status: 0, err: String((e as Error)?.message || e).slice(0, 240) }; }
}

// guarda en la veterinaria lo que se mandó, releyendo cada registro justo antes para no pisar cambios de la gente
async function registrar(adm: Any, vet: string, ok: Any[], TODAY: string, hora: string) {
  const now = new Date().toISOString(), rows: Any[] = [], mk = marcas(ok, TODAY, hora), base = Date.now();
  const tids = ok.filter((x) => x.tipo === "turno").map((x) => x.id);
  if (tids.length) {
    const { data } = await adm.from("registros").select("id,pos,data").eq("vet_id", vet).eq("col", "appts").in("id", tids);
    for (const r of data || []) if (!r.data.rem) rows.push({ vet_id: vet, col: "appts", id: r.id, pos: r.pos, data: { ...r.data, rem: mk.rem }, updated_by: "avisos", updated_at: now });
  }
  if (Object.keys(mk.notif).length) {
    const { data: nr } = await adm.from("registros").select("data").eq("vet_id", vet).eq("col", "_meta").eq("id", "notified").maybeSingle();
    rows.push({ vet_id: vet, col: "_meta", id: "notified", pos: 0, data: { ...((nr && nr.data) || {}), ...mk.notif }, updated_by: "avisos", updated_at: now });
  }
  let i = 0;
  for (const x of ok) {
    const k = nid();
    rows.push({ vet_id: vet, col: "messages", id: k, pos: base + (i++) / 1000, updated_by: "avisos", updated_at: now,
      data: { _k: k, date: TODAY, time: hora, clientId: x.clientId, ch: "Email", text: x.text, who: "Envío automático", auto: true } });
  }
  const k = nid();
  rows.push({ vet_id: vet, col: "log", id: k, pos: base + (i++) / 1000, updated_by: "avisos", updated_at: now, data: { _k: k, date: TODAY, time: hora, who: "Envío automático", what: mk.what } });
  const { error } = await adm.from("registros").upsert(rows, { onConflict: "vet_id,col,id" });
  if (error) throw error;
}

async function correr(adm: Any, o: { vet?: string; dry?: boolean; forzar?: boolean; solo?: string[] }) {
  const TODAY = hoyAR(), hora = horaAR(), mes = TODAY.slice(0, 7);
  const { data: sy } = await adm.from("sistema").select("clave,valor").in("clave", ["mail", "avisos"]);
  const sys = Object.fromEntries((sy || []).map((r: Any) => [r.clave, r.valor]));
  const m = sys.mail || {}, est = sys.avisos || {}, limite = Math.max(0, +m.limite || 150);
  let usados = est.mes === mes ? +est.n || 0 : 0;
  const mailOn = !!(m.on && m.service && m.template && m.key);
  const res: Any = { hoy: TODAY, hora, mailOn, usados, limite, vets: [] };
  let vets: string[] = [];
  if (o.vet) vets = [o.vet];
  else { const { data } = await adm.from("vets").select("id,activo"); vets = (data || []).filter((v: Any) => v.activo !== false).map((v: Any) => v.id); }
  let fatal = "", total = 0;
  for (const vet of vets) {
    let S: Any;
    try { S = await cargar(adm, vet); } catch (e) { res.vets.push({ vet, error: String((e as Error)?.message || e) }); continue; }
    if (!S.settings) continue;
    const p = plan(S, TODAY, { forzar: o.forzar, solo: o.solo });
    const rv: Any = { vet, clinic: S.settings.clinic || vet, on: !!p.cfg.on, cfg: p.cfg, skip: p.skip, enviados: 0, errores: [],
      items: p.out.map((x: Any) => ({ tipo: x.tipo, id: x.id, to: x.to, pet: x.pet, client: x.client, cuando: x.cuando, vacuna: x.vacuna || "", subject: x.subject })) };
    res.vets.push(rv);
    if (o.dry || (!p.cfg.on && !o.forzar) || !p.out.length) continue;
    if (!mailOn) { rv.errores.push("El envío de emails del sistema está apagado"); continue; }
    const ok: Any[] = [];
    for (const x of p.out) {
      if (fatal) break;
      if (usados >= limite) { rv.errores.push(`Se llegó al límite de ${limite} emails automáticos de este mes`); break; }
      if (total >= TOPE_CORRIDA) { rv.errores.push("Quedaron avisos para la próxima corrida"); break; }
      const r = await mandar(m, S, x);
      if (r.ok) { ok.push(x); usados++; total++; }
      else {
        rv.errores.push(`${x.to}: ${r.err}`);
        if (r.status === 401 || r.status === 403 || /non-browser|public key|template|service|disabled/i.test(r.err || "")) fatal = r.err || "Error del servicio de email";
      }
      await dormir(1100);
    }
    rv.enviados = ok.length;
    try { if (ok.length) await registrar(adm, vet, ok, TODAY, hora); } catch (e) { rv.errores.push("No se pudo anotar lo enviado: " + String((e as Error)?.message || e)); }
    try {
      await adm.from("registros").upsert({ vet_id: vet, col: "_meta", id: "autoEstado", pos: 0, updated_by: "avisos", updated_at: new Date().toISOString(),
        data: { fecha: TODAY, hora, enviados: ok.length, pendientes: p.out.length - ok.length, error: fatal || rv.errores[0] || "" } }, { onConflict: "vet_id,col,id" });
    } catch (_) { /* no es grave */ }
  }
  res.usados = usados; res.fatal = fatal;
  if (!o.dry) {
    await adm.from("sistema").upsert({ clave: "avisos", actualizado: new Date().toISOString(),
      valor: { mes, n: usados, ultimo: { fecha: TODAY, hora, enviados: total, error: fatal, mailOn } } }, { onConflict: "clave" });
  }
  return res;
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return J({ error: "Método no permitido" }, 405);
  try {
    const adm = createClient(URL_, SRK, { auth: { persistSession: false, autoRefreshToken: false } });
    const b = await req.json().catch(() => ({}));
    // 1) el programador diario
    const hk = req.headers.get("x-avisos-key") || "";
    let CLAVE = CLAVE_ENV;
    if (hk && !CLAVE) { const { data: ck } = await adm.from("config_privada").select("valor").eq("clave", "avisos_key").maybeSingle(); CLAVE = (ck && ck.valor) || ""; }
    if (CLAVE && hk === CLAVE) {
      if (b.dry) return J(await correr(adm, { dry: true, forzar: !!b.forzar, vet: b.vet_id || "" }));
      EdgeRuntime.waitUntil(correr(adm, {}).catch((e) => console.error("avisos", e)));
      return J({ ok: true, empezado: true });
    }
    // 2) alguien desde el sistema: admin de esa veterinaria (solo vista previa) o soporte (también puede mandar)
    const tok = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
    const { data: ud } = await adm.auth.getUser(tok);
    const u = ud?.user;
    if (!u) return J({ error: "La sesión venció: volvé a entrar" }, 401);
    const vet = String(b.vet_id || "");
    if (!vet) return J({ error: "Falta la veterinaria" }, 400);
    const { data: sop } = await adm.from("soporte").select("user_id").eq("user_id", u.id).maybeSingle();
    if (!sop) {
      const { data: mm } = await adm.from("miembros").select("rol,activo").eq("user_id", u.id).eq("vet_id", vet).maybeSingle();
      if (!(mm && mm.activo && mm.rol === "admin")) return J({ error: "Solo el administrador de la veterinaria puede ver esto" }, 403);
    }
    const enviar = !!sop && b.enviar === true;
    const solo = Array.isArray(b.solo) ? b.solo.map(String).slice(0, 20) : undefined;
    return J(await correr(adm, { vet, dry: !enviar, forzar: !enviar || !!b.forzar, solo }));
  } catch (e) {
    console.error(e);
    return J({ error: "Error interno: " + String((e as Error)?.message || e) }, 500);
  }
});
