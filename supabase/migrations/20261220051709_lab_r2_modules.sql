-- Extend the project type allowlist without rewriting saved projects or changing RLS.
set local lock_timeout = '4s';
alter table public.thermoforge_lab_projects
    add constraint thermoforge_lab_projects_r2_check check (
      jsonb_typeof(payload) = 'object' and payload ?& array['id', 'k', 'rows']
      and payload->>'id' = id
      and payload->>'k' in (
        'sieve', 'grade', 'tensile', 'corrosion',
        'leach', 'electro', 'phase', 'heat', 'vickers',
        'stats', 'calibration', 'kinetics', 'arrhenius'
      )
      and jsonb_typeof(payload->'rows') = 'array'
      and jsonb_array_length(payload->'rows') <= 1000
      and octet_length(payload::text) <= 4194304
    ) not valid;
alter table public.thermoforge_lab_projects
    validate constraint thermoforge_lab_projects_r2_check;
alter table public.thermoforge_lab_projects
    drop constraint thermoforge_lab_projects_check;
