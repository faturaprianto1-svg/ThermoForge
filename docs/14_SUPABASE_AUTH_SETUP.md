# ThermoForge accounts and Lab projects

## Hosted app

The official Streamlit app uses Supabase Auth for email/password accounts. Leave your registration tab open for up to 10 minutes. Open the confirmation link on your phone or computer. Your registration tab opens **Overview** automatically, even if you leave the phone at the confirmation screen. To sign in on the phone as well, check the displayed address and choose **Continue to Overview**. The two devices have independent sessions.

Choose **Stop automatic sign-in** before leaving a shared computer. Editing the form, refreshing or closing the tab also stops waiting. If the laptop sleeps, return to the original tab within the time limit to resume checking. After a timeout, sign in manually once you have confirmed your email.

Opening a valid link in the original browser profile with a matching registration marker also signs you in directly. If a different account is signed in, the link leaves it in place. Sign out and use the newly confirmed account's email and password.

Supabase returns a session in the confirmation URL fragment. Avoid sharing this URL. ThermoForge removes the fragment from both the Streamlit frame and the browser address bar, verifies the confirmed identity with Supabase, and rotates the refresh token. The server checks the access token again before opening Overview. A browser marker contains only the pending account ID and expiry, and cannot authorize access.

The waiting tab checks a short-lived receipt through `thermoforge_signup_confirmed`. The request contains the signup ID and a random proof. Only its digest is included in signup metadata. The private lookup checks the confirmation timestamp and account age, returning a single boolean. The server checks the receipt again and makes one password sign-in using the registration fields still in the open form. It checks that the returned user ID matches the registration. Neither the receipt nor the metadata authorizes access. No password is stored in the waiting record or browser storage. Another tab signing in to the same account can also supply a session for independent validation.

After a successful login, the app stores the Auth session in this browser's site storage. A reload verifies the access token against Supabase Auth. The client rotates expiring tokens. **Sign Out** clears local credentials and requests revocation for the current session. Other devices remain signed in. Anyone with access to the browser profile can inspect local storage. Avoid shared browser profiles.

The application loads a profile only for a verified user. A nickname already taken at first sign-in is replaced by a unique member name. Postgres row-level security restricts profiles and projects to the authenticated user ID. ThermoForge keeps passwords and session tokens out of project records. Supabase Auth manages password hashes. Lab sends the saved project, including readings, notes and snapshots, to Postgres. Import source workbooks stay in the browser.

## Existing users

1. Create an account with the same email and confirm it. Previous SQLite credentials are separate. The app does not copy password hashes from the Streamlit container.
2. Open Lab on the same site and in the same browser profile as the earlier installation. Select **Impor proyek lama** once to copy previously saved projects. Keep local data until you have verified the cloud copy. Already matching project IDs are skipped.
3. Wait for **Tersimpan di Supabase**, then open Lab on another device. Pending changes stay in browser storage when available and automatically retry while Lab is open. Use **Coba lagi** after reconnecting. Reload to pick up changes from another device. Conflicting writes create a separate copy. A stale deletion is cancelled.
4. Clearing browser data removes pending changes and old local projects. It also signs you out. Saved cloud projects remain available. Deleting a cloud project removes it for the whole account.

## Deploying another instance

1. Apply the SQL files in `supabase/migrations/` in order with the Supabase CLI. Keep RLS enabled and retain the explicit column grants.
2. Enable email sign-in, keep email verification enabled, configure the Auth Site URL and allow the app's callback URL in Supabase. The hosted URL is `https://thermoforge-v1.streamlit.app/`. Configure [custom SMTP](https://supabase.com/docs/guides/auth/auth-smtp) for registration outside the Supabase project team. Verify an actual email delivery before inviting students.
3. Set these environment variables or top-level keys in Streamlit Secrets. Use only the **publishable** key. The official hostname has public client configuration built in. Other installations opt in explicitly.

```toml
THERMOFORGE_SUPABASE_URL = "https://YOUR_PROJECT_REF.supabase.co"
THERMOFORGE_SUPABASE_PUBLISHABLE_KEY = "sb_publishable_REPLACE_ME"
```

4. Test registration and confirmation in two separate browser profiles. Verify the first profile reaches Overview before pressing Continue in the second. Test sign-in, refresh, project save and sign-out. Confirm that a separate account cannot view the first user's projects. The Auth screen should report Supabase Auth. Cloud requests fail closed if the database is unreachable.

## Legacy installations

Local runs without cloud configuration use SQLite and browser-only Lab storage. The older server-side account store described below is for existing installations using a custom `thermoforge_users` table. It does not provide Lab sync. The optional Blast Furnace Research Simulator tables have separate configuration.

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
