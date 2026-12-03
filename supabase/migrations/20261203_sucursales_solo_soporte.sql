-- Solo soporte puede sumar una segunda sucursal a una veterinaria
-- (para que no se cuelguen varias veterinarias de una sola cuenta).
create or replace function public.limitar_sucursales() returns trigger
language plpgsql set search_path = public, pg_temp as $$
begin
  if new.col <> 'branches' or auth.uid() is null or public.es_soporte() then return new; end if;
  -- editar una sucursal que ya existe está permitido (el upsert también dispara el insert)
  if exists (select 1 from public.registros r where r.vet_id = new.vet_id and r.col = 'branches' and r.id = new.id) then return new; end if;
  if exists (select 1 from public.registros r where r.vet_id = new.vet_id and r.col = 'branches') then
    raise exception 'Solo soporte puede sumar sucursales' using errcode = '42501';
  end if;
  return new;
end $$;
revoke all on function public.limitar_sucursales() from public, anon, authenticated;
drop trigger if exists limitar_sucursales on public.registros;
create trigger limitar_sucursales before insert on public.registros
  for each row execute function public.limitar_sucursales();
