-- Configuración del sistema (por ahora: el servicio de envío de mails, igual para todas las veterinarias).
-- La leen todos los usuarios con sesión (el navegador la necesita para mandar); solo soporte la cambia.
create table if not exists public.sistema (
  clave text primary key,
  valor jsonb not null default '{}'::jsonb,
  actualizado timestamptz not null default now()
);
alter table public.sistema enable row level security;
revoke all on public.sistema from public, anon;
grant select, insert, update on public.sistema to authenticated;
create policy sistema_leer on public.sistema for select to authenticated using (true);
create policy sistema_soporte_ins on public.sistema for insert to authenticated with check (public.es_soporte());
create policy sistema_soporte_upd on public.sistema for update to authenticated using (public.es_soporte()) with check (public.es_soporte());
