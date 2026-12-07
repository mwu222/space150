-- Repeating schedule entries (Schedule → edit a block → Repeat).
-- task_id set → a to-do task repeats and is ticked done per day (done_days);
-- otherwise an item repeats (title, kind/tag_id, duration_min).
-- The app works out which days a rule lands on from unit/every/weekdays; nothing is copied per day.
create table if not exists public.repeat_rules (
  id           uuid primary key default gen_random_uuid(),
  user_id      uuid not null default auth.uid() references auth.users(id) on delete cascade,
  task_id      uuid references public.tasks(id) on delete cascade,
  title        text not null default '' check (char_length(title) <= 200),
  kind         text not null default 'other' check (kind in ('class', 'social', 'deadline', 'other')),
  tag_id       uuid references public.schedule_tags(id) on delete set null,
  duration_min int  not null default 30 check (duration_min between 5 and 1440),
  start_day    date not null,
  start_min    int  not null check (start_min between 0 and 1439),
  unit         text not null check (unit in ('day', 'week', 'month')),
  every        int  not null default 1 check (every between 1 and 99),
  weekdays     smallint[] not null default '{}',   -- 0 = Sunday … 6 = Saturday, used when unit = 'week'
  end_day      date check (end_day is null or end_day >= start_day - 1),
  skip_days    date[] not null default '{}',       -- single days removed or moved out of the series
  done_days    date[] not null default '{}',       -- days a repeating to-do task was ticked done
  created_at   timestamptz not null default now()
);
-- If an earlier version of this table already exists, add the columns it may be missing.
alter table public.repeat_rules add column if not exists tag_id uuid references public.schedule_tags(id) on delete set null;
alter table public.repeat_rules add column if not exists done_days date[] not null default '{}';

create index if not exists repeat_rules_user_idx on public.repeat_rules (user_id);

alter table public.repeat_rules enable row level security;
drop policy if exists "repeat_rules are private" on public.repeat_rules;
create policy "repeat_rules are private" on public.repeat_rules
  for all using (user_id = auth.uid())
  with check (
    user_id = auth.uid()
    and (task_id is null or exists (select 1 from public.tasks t where t.id = task_id and t.user_id = auth.uid()))
    and (tag_id is null or exists (select 1 from public.schedule_tags g where g.id = tag_id and g.user_id = auth.uid()))
  );

-- Live updates across devices and between the Home and Schedule pages.
do $$ begin
  alter publication supabase_realtime add table public.repeat_rules;
exception when duplicate_object then null; end $$;
