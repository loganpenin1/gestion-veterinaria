-- «Última actividad» de cada veterinaria: no cuentan los guardados de soporte
-- (la app los marca con updated_by = 'soporte~…') ni los envíos automáticos ('avisos').
CREATE OR REPLACE FUNCTION public.uso_sistema()
 RETURNS jsonb
 LANGUAGE plpgsql
 STABLE SECURITY DEFINER
 SET search_path TO 'public', 'storage'
AS $function$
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
              max(updated_at) filter (where updated_by is null or (updated_by not like 'soporte%' and updated_by <> 'avisos')) as ultima,
              count(*) filter (where col = 'pets') as mascotas,
              count(*) filter (where col = 'messages' and data->>'ch' = 'Email' and data->>'date' >= mes) as emails_mes
       from public.registros group by vet_id) x), '[]'::jsonb)
  ) into r;
  return r;
end $function$;
