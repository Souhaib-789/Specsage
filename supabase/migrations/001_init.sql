create extension if not exists vector;

create table projects (
  id uuid primary key default gen_random_uuid(),
  owner_id uuid not null references auth.users,
  name text not null,
  created_at timestamptz default now()
);

create table documents (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references projects on delete cascade,
  doc_type text not null check (doc_type in ('prd','kb','pr')),
  title text not null,
  feature text,
  version text,
  external_id text,                -- PR number, so re-ingesting updates instead of duplicating
  source_updated_at timestamptz,   -- for freshness checks later
  meta jsonb default '{}',         -- parsed kh-meta block
  created_at timestamptz default now(),
  unique (project_id, doc_type, external_id)
);

create table chunks (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references projects on delete cascade,
  document_id uuid not null references documents on delete cascade,
  section text,
  content text not null,
  embedding vector(1536),
  tsv tsvector generated always as (to_tsvector('english', content)) stored
);
create index on chunks using hnsw (embedding vector_cosine_ops);
create index on chunks using gin (tsv);

create table requirements (
  id uuid primary key default gen_random_uuid(),
  project_id uuid not null references projects on delete cascade,
  document_id uuid not null references documents on delete cascade,  -- the PRD
  req_key text not null,           -- e.g. 'REF-1'
  text text not null,
  feature text,
  unique (project_id, req_key)
);

create table coverage (
  id uuid primary key default gen_random_uuid(),
  requirement_id uuid not null references requirements on delete cascade,
  pr_document_id uuid not null references documents on delete cascade,
  status text not null check (status in ('covered','partial','not_found','conflict')),
  note text,
  checked_at timestamptz default now(),
  unique (requirement_id, pr_document_id)
);

-- Row-level security: users only see their own projects' data
alter table projects enable row level security;
create policy "own projects" on projects
  using (owner_id = auth.uid()) with check (owner_id = auth.uid());
-- Repeat the idea for the other tables:
-- using (project_id in (select id from projects where owner_id = auth.uid()))