# Supabase Cloud Auth Setup Guide (Optional Persistent Storage)

By default, ThermoForge's authentication module runs in **hybrid mode**:
- **Local / Default:** Stores registered accounts inside `data/auth/thermoforge_users.db` (SQLite).
- **Cloud Persistent (Recommended for Streamlit Community Cloud):** Automatically switches to **Supabase** as soon as `[supabase]` credentials are configured in `.streamlit/secrets.toml` (locally) or **App Settings -> Secrets** (on Streamlit Community Cloud).

Because Streamlit Community Cloud containers are ephemeral across sleep/restarts, enabling Supabase ensures registered user accounts stay permanent.

---

## 1. Create a Free Supabase Project
1. Sign up or log in at [https://supabase.com](https://supabase.com).
2. Create a new project (choose a nearby region such as Singapore).

## 2. Create the `thermoforge_users` Table
Open **SQL Editor -> New query** in your Supabase dashboard and run:

```sql
create table if not exists public.thermoforge_users (
    id bigint generated always as identity primary key,
    email text not null unique,
    nickname text not null,
    password_hash text not null,
    created_at timestamptz not null default now(),
    last_login_at timestamptz
);

create index if not exists idx_thermoforge_users_email
    on public.thermoforge_users (email);

create unique index if not exists idx_thermoforge_users_nickname_ci
    on public.thermoforge_users (lower(btrim(nickname)));

alter table public.thermoforge_users enable row level security;
```

Enabling Row Level Security (`RLS`) keeps the table private from public browser keys while allowing ThermoForge's server-side `service_role_key` to read and create user records safely.

## 3. Add Credentials to Streamlit Community Cloud Secrets
In your Supabase project, go to **Project Settings -> API** and copy:
- **Project URL** (`https://xxxxx.supabase.co`)
- **`service_role` secret key** (never commit this key to GitHub!)

Then open your app in **Streamlit Community Cloud -> Settings -> Secrets** and paste:

```toml
[supabase]
url = "https://YOUR_PROJECT_REF.supabase.co"
service_role_key = "YOUR_SUPABASE_SERVICE_ROLE_KEY"
table = "thermoforge_users"
```

Save Secrets and reboot the app once. The login/registration screen will automatically display:
`Storage: Cloud database active (Supabase).`

## 4. Additional Tables for Blast Furnace Research Simulator (Phases 2-5)
To persist raw material yard stocks, charging drafts, and staged experiment configurations (`BF-YYYY-NNNNNN`) across Streamlit Community Cloud container restarts, run the following additive SQL in **Supabase SQL Editor**:

```sql
create table if not exists public.bf_material_stock (
    id bigint generated always as identity primary key,
    owner_email text not null,
    material_id text not null,
    quantity_kg double precision not null,
    updated_at timestamptz not null default now(),
    unique (owner_email, material_id)
);

create index if not exists idx_bf_material_stock_owner
    on public.bf_material_stock (owner_email);

alter table public.bf_material_stock enable row level security;

create table if not exists public.bf_charging_drafts (
    owner_email text primary key,
    entries_json jsonb not null default '[]'::jsonb,
    process_params_json jsonb not null default '{}'::jsonb,
    updated_at timestamptz not null default now()
);

alter table public.bf_charging_drafts enable row level security;

create table if not exists public.bf_experiments (
    id bigint generated always as identity primary key,
    experiment_code text not null unique,
    owner_email text not null,
    status text not null,
    config_json jsonb not null,
    process_summary_json jsonb,
    duration_seconds integer not null default 3600,
    started_at timestamptz,
    ends_at timestamptz,
    completed_at timestamptz,
    claimed_at timestamptz,
    created_at timestamptz not null default now()
);

create index if not exists idx_bf_experiments_owner
    on public.bf_experiments (owner_email, id desc);

alter table public.bf_experiments enable row level security;

create table if not exists public.bf_inventory_items (
    id bigint generated always as identity primary key,
    item_code text not null unique,
    experiment_code text not null unique,
    owner_email text not null,
    product_id text not null,
    product_name text not null,
    product_category text not null,
    rarity_id text not null,
    rarity_label text not null,
    rarity_roll integer not null,
    product_mass_kg double precision not null,
    chemical_composition_json jsonb not null default '{}'::jsonb,
    process_conditions_json jsonb not null default '{}'::jsonb,
    research_notes text not null default '',
    acquired_at timestamptz not null default now()
);

create index if not exists idx_bf_inventory_owner
    on public.bf_inventory_items (owner_email, id desc);

alter table public.bf_inventory_items enable row level security;
```
