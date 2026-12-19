-- Passwords, confirmed email addresses and sessions are managed by Supabase Auth.
create table public.thermoforge_profiles (
    user_id uuid primary key default auth.uid() references auth.users(id) on delete cascade,
    nickname text not null check (
      char_length(nickname) between 2 and 32 and nickname !~ '[[:cntrl:]<>]'
      and nickname = btrim(regexp_replace(nickname, '[[:space:]]+', ' ', 'g'))
    )
);
create unique index thermoforge_profiles_nickname on public.thermoforge_profiles (lower(nickname));
alter table public.thermoforge_profiles enable row level security;
revoke all on table public.thermoforge_profiles from public, anon, authenticated;
grant select, insert (nickname) on public.thermoforge_profiles to authenticated;
create policy "Read own profile" on public.thermoforge_profiles
    for select to authenticated using ((select auth.uid()) = user_id);
create policy "Claim own nickname" on public.thermoforge_profiles
    for insert to authenticated with check ((select auth.uid()) = user_id);

-- A revision is an opaque optimistic-concurrency token. Each save replaces it.
create table public.thermoforge_lab_projects (
    user_id uuid not null default auth.uid() references auth.users(id) on delete cascade,
    id text not null check (id ~ '^[0-9a-f]{32}$'),
    revision uuid not null default gen_random_uuid(),
    payload jsonb not null check (
      jsonb_typeof(payload) = 'object' and payload ?& array['id', 'k', 'rows']
      and payload->>'id' = id
      and payload->>'k' in ('sieve', 'grade', 'tensile', 'corrosion')
      and jsonb_typeof(payload->'rows') = 'array'
      and jsonb_array_length(payload->'rows') <= 1000
      and octet_length(payload::text) <= 4194304
    ),
    primary key (user_id, id)
);
alter table public.thermoforge_lab_projects enable row level security;
revoke all on table public.thermoforge_lab_projects from public, anon, authenticated;
grant select, insert (id, revision, payload), update (revision, payload), delete
    on public.thermoforge_lab_projects to authenticated;
create policy "Manage own Lab projects" on public.thermoforge_lab_projects
    for all to authenticated using ((select auth.uid()) = user_id)
    with check ((select auth.uid()) = user_id);
