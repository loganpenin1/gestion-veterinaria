-- Recordatorios automáticos (función «avisos»): clave interna del programador y corrida diaria a las 10 de Argentina.
create table if not exists public.config_privada (
  clave text primary key,
  valor text not null,
  actualizado timestamptz not null default now()
);
alter table public.config_privada enable row level security;   -- sin políticas: solo la lee el servidor
revoke all on public.config_privada from anon, authenticated;
insert into public.config_privada (clave, valor)
values ('avisos_key', replace(gen_random_uuid()::text,'-','') || replace(gen_random_uuid()::text,'-',''))
on conflict (clave) do nothing;

create extension if not exists pg_net;
create extension if not exists pg_cron;

select cron.unschedule(jobid) from cron.job where jobname = 'vethub-avisos';
select cron.schedule('vethub-avisos', '0 13 * * *', $job$
  select net.http_post(
    url := 'https://wjuzclpdzicsaclabgar.supabase.co/functions/v1/avisos',
    headers := jsonb_build_object('Content-Type','application/json','x-avisos-key',(select valor from public.config_privada where clave='avisos_key')),
    body := '{}'::jsonb,
    timeout_milliseconds := 20000)
$job$);
