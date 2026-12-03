// Cuentas de usuario de las veterinarias: crear, cambiar clave, activar/desactivar y cambiar rol.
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
const ROLES = new Set(["admin", "vet", "rec", "pelu"]);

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

    const login = String(b.login || "").trim().toLowerCase();
    const rol = ROLES.has(String(b.rol)) ? String(b.rol) : "vet";
    const pw = String(b.password || "");
    const findAcc = async () => (await adm.from("cuentas").select("user_id,login").eq("login", login).maybeSingle()).data;

    if (b.accion === "crear") {
      if (!/^[a-z0-9._-]{2,40}$/.test(login)) return J({ error: "El usuario solo puede tener letras, números, punto, guion y guion bajo" }, 400);
      const acc = await findAcc();
      if (acc) {
        // la persona ya tiene cuenta (por ejemplo trabaja en otra veterinaria): se la suma solo si lo piden
        if (!b.sumar) return J({ error: "Ese usuario ya existe en el sistema. Si es la misma persona que trabaja en otra veterinaria, tildá «Ya tiene usuario en otra veterinaria»; si no, elegí otro usuario.", existe: true }, 409);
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

    if (b.accion === "clave") {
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
    return J({ error: "Acción desconocida" }, 400);
  } catch (e) {
    return J({ error: String((e as Error)?.message || e) }, 500);
  }
});
