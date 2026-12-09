-- A small note on each event (schedule_items: Day/Week) and Month item (month_items).
alter table public.schedule_items add column if not exists note text;
alter table public.month_items add column if not exists note text;

alter table public.schedule_items drop constraint if exists schedule_items_note_check;
alter table public.schedule_items add constraint schedule_items_note_check check (note is null or char_length(note) <= 500);
alter table public.month_items drop constraint if exists month_items_note_check;
alter table public.month_items add constraint month_items_note_check check (note is null or char_length(note) <= 500);
