// Qué recordatorios automáticos corresponden hoy para una veterinaria. Sin acceso a red: solo decide y arma los textos.
import { renderer } from "./render.js";

export const AUTO_DEF = { on: false, turnos: true, vacunas: true, vacDias: 7, vencida: true };
const okMail = (e) => /^[^\s@,;]+@[^\s@,;]+\.[^\s@,;]+$/.test(String(e || "").trim());
const fechaDe = (n) => (typeof n === "string" ? n : (n && n.date) || "");

// S: estado de la veterinaria; TODAY: AAAA-MM-DD en hora argentina.
// o.forzar: calcula aunque estén apagados (para la vista previa). o.solo: lista de ids a mandar (pruebas de soporte).
export function plan(S, TODAY, o = {}) {
  const cfg = Object.assign({}, AUTO_DEF, (S.settings || {}).auto || {});
  const out = [], skip = { sinEmail: 0, otroDia: 0 };
  if (!cfg.on && !o.forzar) return { cfg, out, skip };
  const R = renderer(S, TODAY);
  const solo = o.solo && o.solo.length ? new Set(o.solo) : null;
  const add = (x) => { if (!solo || solo.has(x.id)) out.push(x); };

  // turnos de mañana, pedidos o confirmados, que nadie recordó todavía
  if (cfg.turnos) {
    const T1 = R.D(1);
    for (const a of S.appts || []) {
      if (!a || a.date !== T1 || !["pedido", "confirmado"].includes(a.status) || a.rem) continue;
      const p = R.pet(a.petId), c = p && R.client(p.clientId);
      if (!p || p.dead || !c) continue;
      if (!okMail(c.email)) { skip.sinEmail++; continue; }
      const t = R.tplRender("turno", R.apptVars(a));
      add({ tipo: "turno", id: a.id, clientId: c.id, to: c.email.trim(), pet: p.name, client: c.name, cuando: `${a.date} ${a.start}`,
        subject: t.subject, text: t.body, html: R.emailHTML(t.body, { br: a.br }) });
    }
  }

  // vacunas y desparasitaciones: la última aplicación de cada producto por mascota (como la libreta)
  if (cfg.vacunas) {
    const dias = Math.max(1, Math.min(30, +cfg.vacDias || 7)), N = S.notified || {}, last = {}, vistos = new Set();
    for (const a of S.apps || []) { if (!a) continue; const k = a.petId + "|" + a.prod; if (!last[k] || last[k].date < a.date) last[k] = a; }
    const cand = Object.values(last).filter((a) => a.next).map((a) => ({ ...a, days: R.diff(a.next, TODAY) })).sort((x, y) => x.days - y.days);
    for (const r of cand) {
      const n = N[r.id];
      let k = "";
      if (r.days >= 0 && r.days <= dias && !n) k = "vacuna";
      else if (cfg.vencida && r.days <= -7 && r.days >= -14 && !(n && (n.n2 || fechaDe(n) >= r.next))) k = "vencida";
      if (!k) continue;
      const p = R.pet(r.petId), c = p && R.client(p.clientId);
      if (!p || p.dead || !c) continue;
      if (!okMail(c.email)) { skip.sinEmail++; continue; }
      if (vistos.has(c.id)) { skip.otroDia++; continue; } // como mucho un aviso de vacunas por dueño por día
      vistos.add(c.id);
      const t = R.tplRender("vacuna", R.vacVars(r));
      add({ tipo: k, id: r.id, clientId: c.id, to: c.email.trim(), pet: p.name, client: c.name, cuando: r.next,
        vacuna: R.prod(r.prod).name, subject: t.subject, text: t.body, html: R.emailHTML(t.body, { br: p.br }) });
    }
  }
  return { cfg, out, skip };
}

// Lo que hay que guardar en la veterinaria después de mandar: turno recordado, vacuna avisada, mensaje y actividad.
export function marcas(ok, TODAY, hora) {
  const rem = { date: TODAY, time: hora, ch: ["Email"], who: "Envío automático", auto: true };
  const notif = {};
  for (const x of ok) if (x.tipo !== "turno") notif[x.id] = x.tipo === "vencida" ? { date: TODAY, ch: "Email", auto: true, n2: true } : { date: TODAY, ch: "Email", auto: true };
  const nt = ok.filter((x) => x.tipo === "turno").length, nv = ok.length - nt;
  const partes = [nt ? `${nt} de turno${nt === 1 ? "" : "s"}` : "", nv ? `${nv} de vacuna${nv === 1 ? "" : "s"}` : ""].filter(Boolean).join(" y ");
  const what = `Mandó ${ok.length} recordatorio${ok.length === 1 ? "" : "s"} automático${ok.length === 1 ? "" : "s"} por email (${partes})`;
  return { rem, notif, what };
}
