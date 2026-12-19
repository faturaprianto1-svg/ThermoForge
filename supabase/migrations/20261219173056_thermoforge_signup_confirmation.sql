-- This is a wake-up signal for an open registration form, never a login grant.
-- A missing, old, unconfirmed or unrelated account always yields the same false.
create schema thermoforge_private;
revoke all on schema thermoforge_private from public, anon, authenticated;
grant usage on schema thermoforge_private to anon;

-- Keep the privileged lookup outside the Data API. It reads one primary key
-- and returns no account details. The random proof is independent of passwords.
create function thermoforge_private.signup_confirmed(signup_id uuid, proof text)
returns boolean
language sql stable security definer
set search_path = ''
as $$
    select exists (
        select 1
        from auth.users as u
        where (select auth.uid()) is null
          and (select auth.jwt() ->> 'role') = 'anon'
          and pg_catalog.length(proof) = 64
          and u.id = signup_id
          and u.created_at > pg_catalog.now() - interval '10 minutes'
          and u.email_confirmed_at is not null
          and u.deleted_at is null
          and u.raw_user_meta_data ->> 'tf_signup_digest' =
              pg_catalog.encode(pg_catalog.sha256(pg_catalog.convert_to(proof, 'UTF8')), 'hex')
    );
$$;
revoke all on function thermoforge_private.signup_confirmed(uuid, text)
    from public, anon, authenticated, service_role;
grant execute on function thermoforge_private.signup_confirmed(uuid, text) to anon;

create function public.thermoforge_signup_confirmed(signup_id uuid, proof text)
returns boolean
language sql stable security invoker
set search_path = ''
as $$
    select thermoforge_private.signup_confirmed(signup_id, proof);
$$;
revoke all on function public.thermoforge_signup_confirmed(uuid, text)
    from public, anon, authenticated, service_role;
grant execute on function public.thermoforge_signup_confirmed(uuid, text) to anon;
