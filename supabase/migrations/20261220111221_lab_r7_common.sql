-- Extend the project type allowlist without rewriting saved projects or changing RLS.
set local lock_timeout = '4s';
alter table public.thermoforge_lab_projects
    add constraint thermoforge_lab_projects_r7_check check (
      jsonb_typeof(payload) = 'object' and payload ?& array['id', 'k', 'rows']
      and jsonb_typeof(payload->'id') = 'string' and jsonb_typeof(payload->'k') = 'string'
      and payload->>'id' = id
      and payload->>'k' in (
        'sieve', 'grade', 'tensile', 'corrosion',
        'leach', 'electro', 'phase', 'heat', 'vickers',
        'stats', 'calibration', 'kinetics', 'arrhenius',
        'plant', 'furnace', 'thermo', 'coal', 'flow', 'thermal', 'control', 'compute',
        'casting', 'forming', 'welding', 'coating', 'inspection', 'fracture',
        'sampling', 'mineralogy', 'footprint', 'recycle', 'finance', 'safety',
        'alloy', 'critical', 'powder', 'scale', 'battery', 'engine',
        'resistivity', 'magnetic', 'composite', 'ceramic', 'creep', 'xbar',
        'water', 'pitting', 'fractions', 'selectivity', 'sharing', 'diversity', 'wear', 'marine',
        'convert', 'calculus', 'regression', 'work', 'gas', 'calorimetry',
        'drawing', 'symbols', 'glossary', 'references', 'figures', 'fieldbook',
        'values', 'civic', 'ethics', 'stewardship', 'outreach', 'activity'
      )
      and jsonb_typeof(payload->'rows') = 'array'
      and jsonb_array_length(payload->'rows') <= 1000
      and octet_length(payload::text) <= 4194304
    ) not valid;
alter table public.thermoforge_lab_projects
    validate constraint thermoforge_lab_projects_r7_check;
alter table public.thermoforge_lab_projects
    drop constraint thermoforge_lab_projects_r6_check;
