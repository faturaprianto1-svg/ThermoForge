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
