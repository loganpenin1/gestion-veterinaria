-- Panel de soporte: tamaño de la base y de los archivos, y uso por veterinaria. Solo soporte.
create or replace function public.uso_sistema()
returns jsonb
language plpgsql
stable
security definer
set search_path = public, storage
as $$
declare
  hoy timestamp := (now() at time zone 'America/Argentina/Buenos_Aires');
  mes text := to_char(hoy, 'YYYY-MM') || '-01';
  d30 text := to_char(hoy - interval '30 days', 'YYYY-MM-DD');
  r jsonb;
begin
  if not public.es_soporte() then
    raise exception 'Solo soporte';
  end if;
  select jsonb_build_object(
    'db_bytes', pg_database_size(current_database()),
    'registros_bytes', pg_total_relation_size('public.registros'),
    'archivos', (select jsonb_build_object('n', count(*), 'bytes', coalesce(sum((metadata->>'size')::bigint),0)) from storage.objects where bucket_id = 'archivos'),
    'vets', coalesce((select jsonb_agg(x) from (
       select vet_id,
              count(*) as filas,
              sum(pg_column_size(data))::bigint as bytes,
              count(*) filter (where col = 'log' and data->>'date' >= d30 and coalesce(data->>'who','') not in ('Soporte','Envío automático')) as acciones30,
              max(updated_at) filter (where updated_by is distinct from 'soporte' and updated_by is distinct from 'avisos') as ultima,
              count(*) filter (where col = 'pets') as mascotas,
              count(*) filter (where col = 'messages' and data->>'ch' = 'Email' and data->>'date' >= mes) as emails_mes
       from public.registros group by vet_id) x), '[]'::jsonb)
  ) into r;
  return r;
end $$;
revoke all on function public.uso_sistema() from public, anon;
grant execute on function public.uso_sistema() to authenticated;
