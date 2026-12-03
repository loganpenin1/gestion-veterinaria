// «Me olvidé la contraseña»: manda un link de un solo uso (vence en 1 hora) al email del usuario
// y después cambia la contraseña con ese link. Responde siempre lo mismo para no revelar qué usuarios existen.
import { createClient } from "npm:@supabase/supabase-js@2";

const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const PRIV = Deno.env.get("EMAILJS_PRIVATE_KEY") || "";
const BASE = "https://loganpenin1.github.io/gestion-veterinaria/";
const BASES = [/^https:\/\/loganpenin1\.github\.io\/gestion-veterinaria\/$/, /^http:\/\/(localhost|127\.0\.0\.1)(:\d+)?\/.*$/];
const VENCE_MIN = 60, TOPE_USUARIO = 3, TOPE_GLOBAL = 30; // pedidos por hora
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const J = (b: unknown, s = 200) => new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
const GEN = { ok: true, msg: "Si ese usuario tiene un email cargado, en unos minutos le llega un link para elegir una contraseña nueva." };
const okMail = (e: unknown) => /^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]+$/.test(String(e || "").trim());
const esc = (s: unknown) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]!));
async function sha(t: string) {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(t));
  return [...new Uint8Array(d)].map((b) => b.toString(16).padStart(2, "0")).join("");
}
const token = () => [...crypto.getRandomValues(new Uint8Array(24))].map((b) => b.toString(16).padStart(2, "0")).join("");
// deno-lint-ignore no-explicit-any
type Any = any;

function html(nombre: string, login: string, link: string) {
  const ac = "#6B2FA3";
  return `<div style="background:#F8F7FC;padding:24px 12px;font-family:Arial,Helvetica,sans-serif"><table role="presentation" cellpadding="0" cellspacing="0" width="100%" style="max-width:520px;margin:0 auto;background:#ffffff;border-radius:14px;overflow:hidden;border:1px solid #E6E1F2;border-collapse:separate"><tr><td style="background:${ac};padding:16px 22px;color:#ffffff;font-size:19px;font-weight:bold">VetHub</td></tr><tr><td style="padding:26px 24px 10px;color:#222222;font-size:15px;line-height:1.6"><p style="margin:0 0 16px">Hola ${esc(nombre)}:</p><p style="margin:0 0 16px">Pediste cambiar la contraseña de tu usuario <b>${esc(login)}</b>. Tocá el botón para elegir una nueva:</p><p style="margin:0 0 18px"><a href="${esc(link)}" style="display:inline-block;background:${ac};color:#ffffff;text-decoration:none;padding:12px 20px;border-radius:10px;font-weight:bold">Elegir contraseña nueva</a></p><p style="margin:0 0 16px;color:#555555;font-size:13.5px">El link sirve una sola vez y vence en una hora. Si no fuiste vos, ignorá este email: tu contraseña sigue igual.</p></td></tr><tr><td style="padding:12px 24px 16px;background:#F8F7FC;color:#888888;font-size:12px;border-top:1px solid #EEEAF6">VetHub · gestión veterinaria</td></tr></table></div>`;
}

async function mandar(adm: Any, to: string, nombre: string, login: string, link: string) {
  const { data } = await adm.from("sistema").select("valor").eq("clave", "mail").maybeSingle();
  const m = (data && data.valor) || {};
  if (!(m.on && m.service && m.template && m.key)) return false;
  const text = `Hola ${nombre}:\n\nPediste cambiar la contraseña de tu usuario ${login}. Entrá a este link para elegir una nueva (sirve una sola vez y vence en una hora):\n${link}\n\nSi no fuiste vos, ignorá este email: tu contraseña sigue igual.\n\nVetHub`;
  const r = await fetch("https://api.emailjs.com/api/v1.0/email/send", {
    method: "POST", headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ service_id: m.service, template_id: m.template, user_id: m.key, ...(PRIV ? { accessToken: PRIV } : {}),
      template_params: { to_email: to, subject: "Cambiar tu contraseña de VetHub", message: text, message_html: html(nombre, login, link),
        from_name: "VetHub", reply_to: m.sender || "", title: "Cambiar tu contraseña de VetHub", name: "VetHub", email: m.sender || "", time: new Date().toLocaleString("es-AR") } }),
  });
  if (!r.ok) console.error("recupero: email", r.status, (await r.text()).slice(0, 200));
  return r.ok;
}

// el email de contacto de la cuenta, o el que tenga cargado en su perfil de alguna veterinaria
async function emailDe(adm: Any, acc: Any) {
  if (okMail(acc.email_contacto)) return String(acc.email_contacto).trim();
  const { data: ms } = await adm.from("miembros").select("vet_id,perfil_id,activo").eq("user_id", acc.user_id);
  for (const m of ms || []) {
    if (!m.activo || !m.perfil_id) continue;
    const { data: r } = await adm.from("registros").select("data").eq("vet_id", m.vet_id).eq("col", "users").eq("id", m.perfil_id).maybeSingle();
    const e = r && r.data && r.data.email;
    if (okMail(e)) return String(e).trim();
  }
  return "";
}

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return J({ error: "Método no permitido" }, 405);
  try {
    const adm = createClient(URL_, SRK, { auth: { persistSession: false, autoRefreshToken: false } });
    const b = await req.json().catch(() => ({}));

    if (b.accion === "pedir") {
      const login = String(b.login || "").trim().toLowerCase().replace(/@.*$/, "");
      if (!/^[a-z0-9._-]{1,40}$/.test(login)) return J(GEN);
      const hace = new Date(Date.now() - 3600e3).toISOString();
      const [{ count: glob }, { count: mio }] = await Promise.all([
        adm.from("recuperos").select("id", { count: "exact", head: true }).gte("creado", hace),
        adm.from("recuperos").select("id", { count: "exact", head: true }).eq("login", login).gte("creado", hace),
      ]);
      if ((glob || 0) >= TOPE_GLOBAL || (mio || 0) >= TOPE_USUARIO) return J(GEN);
      const { data: acc } = await adm.from("cuentas").select("user_id,login,nombre,email_contacto").eq("login", login).maybeSingle();
      const email = acc ? await emailDe(adm, acc) : "";
      if (!acc || !email) { await adm.from("recuperos").insert({ login, user_id: acc ? acc.user_id : null, motivo: acc ? "sin email" : "no existe" }); return J(GEN); }
      const t = token(), base = BASES.some((r) => r.test(String(b.base || ""))) ? String(b.base) : BASE;
      await adm.from("recuperos").insert({ login, user_id: acc.user_id, hash: await sha(t), expira: new Date(Date.now() + VENCE_MIN * 60e3).toISOString() });
      const nombre = String(acc.nombre || login).replace(/^(Dra?|Enf|Lic)\.\s*/, "").split(" ")[0];
      const ok = await mandar(adm, email, nombre, login, `${base}#recuperar=${t}`);
      if (!ok) await adm.from("recuperos").update({ motivo: "no salió el email" }).eq("hash", await sha(t));
      return J(GEN);
    }

    if (b.accion === "validar" || b.accion === "restablecer") {
      const t = String(b.token || "");
      if (!/^[0-9a-f]{48}$/.test(t)) return J({ error: "El link no es válido. Pedí uno nuevo." }, 400);
      const { data: r } = await adm.from("recuperos").select("id,user_id,login,expira,usado").eq("hash", await sha(t)).maybeSingle();
      if (!r || !r.user_id || r.usado || !r.expira || new Date(r.expira) < new Date()) return J({ error: "El link venció o ya se usó. Pedí uno nuevo." }, 400);
      if (b.accion === "validar") return J({ ok: true, login: r.login });
      const pw = String(b.password || "");
      if (pw.length < 6) return J({ error: "La contraseña tiene que tener al menos 6 caracteres" }, 400);
      const { error } = await adm.auth.admin.updateUserById(r.user_id, { password: pw });
      if (error) return J({ error: "No se pudo cambiar la contraseña: " + error.message }, 500);
      await adm.from("recuperos").update({ usado: new Date().toISOString() }).eq("user_id", r.user_id).is("usado", null);
      return J({ ok: true, login: r.login });
    }
    return J({ error: "Acción desconocida" }, 400);
  } catch (e) {
    console.error(e);
    return J({ error: "Error interno" }, 500);
  }
});
