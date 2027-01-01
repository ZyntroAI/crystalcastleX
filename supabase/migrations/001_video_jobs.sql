create extension if not exists vector;

create table if not exists public.video_jobs (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users(id) on delete cascade,
  filename text not null,
  engine text not null,
  status text not null default 'queued',
  prompt text not null,
  asset_url text,
  embedding vector(1536),
  created_at timestamptz not null default now(),
  updated_at timestamptz not null default now()
);

create index if not exists idx_video_jobs_owner_created
  on public.video_jobs (owner_id, created_at desc);

alter table public.video_jobs enable row level security;

create policy "video_jobs_select_own"
  on public.video_jobs for select
  using (auth.uid() = owner_id);

create policy "video_jobs_insert_own"
  on public.video_jobs for insert
  with check (auth.uid() = owner_id);

create policy "video_jobs_update_own"
  on public.video_jobs for update
  using (auth.uid() = owner_id)
  with check (auth.uid() = owner_id);
