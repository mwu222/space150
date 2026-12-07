-- Month items can span several days and have a time (Schedule → Month → tap an item).
-- end_day: last day of the span (null = one day). start_min / end_min: minutes after midnight (null = all day);
-- for a span, start_min is on day and end_min on end_day.
alter table public.month_items add column if not exists end_day date;
alter table public.month_items add column if not exists start_min int;
alter table public.month_items add column if not exists end_min int;

alter table public.month_items drop constraint if exists month_items_span_check;
alter table public.month_items add constraint month_items_span_check check (
  (end_day is null or end_day >= day)
  and (start_min is null or start_min between 0 and 1439)
  and (end_min is null or end_min between 0 and 1439)
);
