alter table public.thermoforge_lab_projects
    add column updated_at timestamptz not null default now();
create function public.thermoforge_touch_project()
returns trigger language plpgsql security invoker set search_path = '' as $$
begin
    new.updated_at := now();
    return new;
end;
$$;
revoke execute on function public.thermoforge_touch_project() from public, anon, authenticated;
create trigger thermoforge_project_time before update on public.thermoforge_lab_projects
    for each row execute function public.thermoforge_touch_project();
