// Cuentas de usuario de las veterinarias: crear, cambiar clave, activar/desactivar, cambiar rol y borrar.
// Corre en el servidor con la clave de servicio (nunca viaja al navegador) y revisa que quien llama
// sea administrador de esa veterinaria o soporte de la plataforma.
import { createClient } from "npm:@supabase/supabase-js@2";

const URL_ = Deno.env.get("SUPABASE_URL")!;
const SRK = Deno.env.get("SUPABASE_SERVICE_ROLE_KEY")!;
const DOM = "cuentas.example.com"; // los usuarios entran con nombre de usuario; el email es interno
const cors = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Headers": "authorization, x-client-info, apikey, content-type",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
};
const J = (b: unknown, s = 200) =>
  new Response(JSON.stringify(b), { status: s, headers: { ...cors, "Content-Type": "application/json" } });
const ROL_OK = /^[a-z0-9_-]{1,30}$/; // roles por defecto o creados por cada veterinaria

Deno.serve(async (req) => {
  if (req.method === "OPTIONS") return new Response("ok", { headers: cors });
  if (req.method !== "POST") return J({ error: "Método no permitido" }, 405);
  try {
    const adm = createClient(URL_, SRK, { auth: { persistSession: false, autoRefreshToken: false } });
    const tok = (req.headers.get("Authorization") || "").replace(/^Bearer\s+/i, "");
    const { data: ud, error: ue } = await adm.auth.getUser(tok);
    const caller = ud?.user;
    if (ue || !caller) return J({ error: "La sesión venció: volvé a entrar" }, 401);

    const b = await req.json().catch(() => ({}));
    const vet = String(b.vet_id || "");
    if (!vet) return J({ error: "Falta la veterinaria" }, 400);
    const { data: sop } = await adm.from("soporte").select("user_id").eq("user_id", caller.id).maybeSingle();
    let ok = !!sop;
    if (!ok) {
      const { data: m } = await adm.from("miembros").select("rol,activo").eq("user_id", caller.id).eq("vet_id", vet).maybeSingle();
      ok = !!(m && m.activo && m.rol === "admin");
    }
    if (!ok) return J({ error: "No tenés permiso para administrar usuarios de esta veterinaria" }, 403);

    // veterinarias: eliminar (papelera), restaurar y borrar definitivamente; solo soporte
    if (["vet_eliminar", "vet_restaurar", "vet_purgar"].includes(b.accion)) {
      if (!sop) return J({ error: "Solo soporte puede eliminar o restaurar veterinarias" }, 403);
      if (b.accion !== "vet_restaurar") {
        const chk = createClient(URL_, SRK, { auth: { persistSession: false, autoRefreshToken: false } });
        const { error: pe } = await chk.auth.signInWithPassword({ email: caller.email!, password: String(b.clave || "") });
        if (pe) return J({ error: "La contraseña no es correcta" }, 401);
      }
      const { data: vrow } = await adm.from("vets").select("id,activo,eliminada").eq("id", vet).maybeSingle();
      if (!vrow) return J({ error: "No existe esa veterinaria" }, 404);
      if (b.accion === "vet_eliminar") {
        const { error } = await adm.from("vets").update({ activo: false, eliminada: new Date().toISOString() }).eq("id", vet);
        if (error) throw error;
        await adm.from("soporte_log").insert({ user_id: caller.id, vet_id: vet, accion: "Eliminó la veterinaria (papelera)" });
        return J({ ok: true });
      }
      if (b.accion === "vet_restaurar") {
        const { error } = await adm.from("vets").update({ activo: true, eliminada: null }).eq("id", vet);
        if (error) throw error;
        await adm.from("soporte_log").insert({ user_id: caller.id, vet_id: vet, accion: "Restauró la veterinaria" });
        return J({ ok: true });
      }
      // borrado definitivo: solo si ya estaba en la papelera
      if (vrow.activo || !vrow.eliminada) return J({ error: "Primero eliminala (queda en la papelera) y después borrala definitivamente" }, 400);
      const { data: mems } = await adm.from("miembros").select("user_id").eq("vet_id", vet);
      const e1 = (await adm.from("registros").delete().eq("vet_id", vet)).error;
      if (e1) throw e1;
      await adm.from("miembros").delete().eq("vet_id", vet);
      let cuentas = 0;
      for (const m of mems || []) {
        const { count } = await adm.from("miembros").select("user_id", { count: "exact", head: true }).eq("user_id", m.user_id);
        const { data: s2 } = await adm.from("soporte").select("user_id").eq("user_id", m.user_id).maybeSingle();
        if (!count && !s2) { await adm.auth.admin.deleteUser(m.user_id); cuentas++; }
      }
      const e2 = (await adm.from("vets").delete().eq("id", vet)).error;
      if (e2) throw e2;
      await adm.from("soporte_log").insert({ user_id: caller.id, vet_id: null, accion: `Borró definitivamente la veterinaria ${vet}` });
      return J({ ok: true, cuentas });
    }

    const login = String(b.login || "").trim().toLowerCase();
    const rol = ROL_OK.test(String(b.rol || "")) ? String(b.rol) : "vet";
    const pw = String(b.password || "");
    const findAcc = async () => (await adm.from("cuentas").select("user_id,login").eq("login", login).maybeSingle()).data;
    const esSoporte = async (uid: string) => !!(await adm.from("soporte").select("user_id").eq("user_id", uid).maybeSingle()).data;
    const otrasVetes = async (uid: string) =>
      (await adm.from("miembros").select("user_id", { count: "exact", head: true }).eq("user_id", uid).neq("vet_id", vet)).count || 0;

    if (b.accion === "crear") {
      if (!/^[a-z0-9._-]{2,40}$/.test(login)) return J({ error: "El usuario solo puede tener letras, números, punto, guion y guion bajo" }, 400);
      const acc = await findAcc();
      if (acc) {
        // la persona ya tiene cuenta (por ejemplo trabaja en otra veterinaria): solo soporte la suma,
        // así un administrador no puede apropiarse de la cuenta de otra veterinaria
        if (!b.sumar) return J({ error: sop ? "Ese usuario ya existe en el sistema. Si es la misma persona que trabaja en otra veterinaria, tildá «Ya tiene usuario en otra veterinaria»; si no, elegí otro usuario." : "Ese usuario ya existe en el sistema: elegí otro. Si es alguien que ya trabaja en otra veterinaria, pedile a soporte que la sume.", existe: true }, 409);
        if (!sop) return J({ error: "Para sumar a alguien que ya tiene usuario en otra veterinaria, pedíselo a soporte" }, 403);
        if (await esSoporte(acc.user_id)) return J({ error: "Esa cuenta es de soporte" }, 403);
        const { data: ya } = await adm.from("miembros").select("user_id").eq("user_id", acc.user_id).eq("vet_id", vet).maybeSingle();
        if (ya) return J({ error: "Ese usuario ya existe en esta veterinaria" }, 409);
        const { error } = await adm.from("miembros").insert({ user_id: acc.user_id, vet_id: vet, perfil_id: b.perfil_id || null, rol, activo: true });
        if (error) throw error;
        return J({ user_id: acc.user_id, existente: true });
      }
      if (b.sumar) return J({ error: "No existe ningún usuario «" + login + "» en otra veterinaria" }, 404);
      if (pw.length < 6) return J({ error: "La contraseña tiene que tener al menos 6 caracteres" }, 400);
      const { data: cu, error: ce } = await adm.auth.admin.createUser({
        email: `${login}@${DOM}`, password: pw, email_confirm: true,
        user_metadata: { login, nombre: String(b.nombre || "") },
      });
      if (ce || !cu.user) return J({ error: ce?.message || "No se pudo crear la cuenta" }, 400);
      const uid = cu.user.id;
      const e1 = (await adm.from("cuentas").insert({ user_id: uid, login, nombre: String(b.nombre || "") })).error;
      const e2 = e1 ? null : (await adm.from("miembros").insert({ user_id: uid, vet_id: vet, perfil_id: b.perfil_id || null, rol, activo: true })).error;
      if (e1 || e2) { await adm.auth.admin.deleteUser(uid); throw e1 || e2; }
      return J({ user_id: uid, existente: false });
    }

    // el resto actúa sobre una cuenta que pertenece a esta veterinaria
    const acc = await findAcc();
    if (!acc) return J({ error: "No existe ese usuario" }, 404);
    const { data: mem } = await adm.from("miembros").select("user_id").eq("user_id", acc.user_id).eq("vet_id", vet).maybeSingle();
    if (!mem && !sop) return J({ error: "Ese usuario no es de esta veterinaria" }, 403);
    if (await esSoporte(acc.user_id)) return J({ error: "Esa cuenta es de soporte: no se administra desde una veterinaria" }, 403);

    if (b.accion === "clave") {
      if (!sop && acc.user_id !== caller.id && await otrasVetes(acc.user_id))
        return J({ error: "Esa persona también trabaja en otra veterinaria: la contraseña la cambia ella desde su perfil, o soporte" }, 403);
      if (pw.length < 6) return J({ error: "La contraseña tiene que tener al menos 6 caracteres" }, 400);
      const { error } = await adm.auth.admin.updateUserById(acc.user_id, { password: pw });
      if (error) throw error;
      return J({ ok: true });
    }
    if (b.accion === "estado") {
      const { error } = await adm.from("miembros").update({ activo: !!b.activo }).eq("user_id", acc.user_id).eq("vet_id", vet);
      if (error) throw error;
      return J({ ok: true });
    }
    if (b.accion === "rol") {
      const { error } = await adm.from("miembros").update({ rol }).eq("user_id", acc.user_id).eq("vet_id", vet);
      if (error) throw error;
      return J({ ok: true });
    }
    if (b.accion === "borrar") {
      // saca a la persona de esta veterinaria; si no trabaja en ninguna otra, borra su cuenta
      if (acc.user_id === caller.id) return J({ error: "No te podés borrar a vos mismo" }, 400);
      if (!mem) return J({ ok: true, cuenta: false });
      const { error } = await adm.from("miembros").delete().eq("user_id", acc.user_id).eq("vet_id", vet);
      if (error) throw error;
      let cuenta = false;
      if (!(await otrasVetes(acc.user_id))) { await adm.auth.admin.deleteUser(acc.user_id); cuenta = true; }
      if (sop) await adm.from("soporte_log").insert({ user_id: caller.id, vet_id: vet, accion: `Borró el usuario ${login}` });
      return J({ ok: true, cuenta });
    }
    return J({ error: "Acción desconocida" }, 400);
  } catch (e) {
    return J({ error: String((e as Error)?.message || e) }, 500);
  }
});
