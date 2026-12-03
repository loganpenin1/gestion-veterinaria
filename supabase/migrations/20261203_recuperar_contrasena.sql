-- «Me olvidé la contraseña» (función «recupero»): el link se guarda solo como hash. Sin políticas: solo lo usa el servidor.
create table if not exists public.recuperos (
  id bigserial primary key,
  login text not null,
  user_id uuid references auth.users(id) on delete cascade,
  hash text unique,
  expira timestamptz,
  usado timestamptz,
  motivo text,
  creado timestamptz not null default now()
);
create index if not exists recuperos_login_creado on public.recuperos (login, creado);
create index if not exists recuperos_creado on public.recuperos (creado);
alter table public.recuperos enable row level security;
revoke all on public.recuperos from anon, authenticated;
