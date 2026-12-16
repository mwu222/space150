# space150: website

Every page is built straight from the design boards in the space150 canvas: Log in / Sign up, Home, Schedule and Study, each with a desktop and a phone version. The markup, styles and behaviour are the boards' own, so the site looks and works like the designs. A small "bridge" for each page connects it to the Supabase backend in `space150-backend.zip`.

## Run it on your computer

You need Node.js 20+ and your Supabase project, with every backend migration pushed (`npx supabase db push --linked` in the backend folder).

1. **Add your keys.** Put `.env.local` in this folder, with `VITE_SUPABASE_URL=...` and `VITE_SUPABASE_ANON_KEY=...`.
2. **Start the site.** Run `npm install`, then `npm run dev`, and open http://localhost:5173.

`npm test` runs the checks (every page on desktop and phone, plus the saving of tasks, focus time, board posts, friend requests, schedule items and decks).

## Repeats: one-time setup

Repeating tasks and items need one new table. In Supabase, open **SQL Editor → New query**, paste `supabase/migrations/20261130000000_repeat_rules.sql` and click **Run** (or copy the file into the backend's `supabase/migrations/` and run `npx supabase db push --linked`). Until then everything else works, and the editor says repeats aren't set up yet.

## Month items that span days: one-time setup

Month items with an end date or a time need three new columns. In Supabase's **SQL Editor**, run `supabase/migrations/20261207000000_month_item_spans.sql` (or push it with the backend's migrations). Until then, the Month editor still saves name, tag and date changes and says why spans and times can't be saved yet.

## Item notes: one-time setup

A note on each event and Month item needs one new column per table. In Supabase's **SQL Editor**, run `supabase/migrations/20261209000000_item_notes.sql`. Until then, everything else saves, and the editor says notes aren't set up yet if you type one.

## How it fits together

```
src/boards/        GENERATED from the design boards. Don't edit these by hand.
  Main.view.tsx      the Home board's markup as React (MainMobile.view.tsx is the phone version)
  Main.logic.ts      the Home board's own logic (timer, to-do, whiteboard, friends …)
  … Login, Schedule, Study the same way; boards.css holds the boards' shared styles
src/bridges/       loads real data into each board and saves its changes to Supabase
src/runtime/dc.tsx  runs a board's logic inside React
src/App.tsx         picks the desktop or phone board (under 860px wide = phone) and the page
src/lib/            backend calls (same as the backend's client folder)
src/state/          sign-in and friends/presence
tools/              the design boards and the converter that produced src/boards
```

**When the designs change:** copy the updated `.dc.html` boards into `tools/design/`, then run `python3 tools/build_boards.py`. Everything in `src/boards` is rebuilt.

`tools/build_boards.py` also makes a few small, listed changes so the boards use real data:
- sample friends, posts and tasks are replaced by yours
- the lamp's friends panel on Home gets a post button for each friend (`tools/lamp_patches.py`)
- Schedule's Month view gets an item editor: span days, times, rename, retag, move (`tools/month_patches.py`)
- Schedule gets copy/paste and repeats (`tools/schedule_patches.py`; the date rules are in `src/lib/repeat.ts`). If a redesigned board changes the markup these patches look for, the build stops and names the patch that no longer matches.
- the "[Image]" placeholder becomes your photo
- the friend photo button opens a real file picker
- "Log out" and "Log in" actually sign you out and in

## Put it online

The same as before: GitHub Desktop → commit → push, and Vercel deploys it. Keep `VITE_SUPABASE_URL` and `VITE_SUPABASE_ANON_KEY` set in Vercel. `vercel.json` makes links like `/schedule` work when someone reloads the page.

## Notes

- **Log in uses your email.** Usernames are for friends to find you.
- **Pages stay open** once visited, so a running timer keeps going while you're on Schedule or Study.
- **When focus time is saved:**
  - Countdown and Stopwatch save when paused, every 2 minutes, and when the tab is hidden.
  - Pomodoro saves when each focus session finishes, so the 🍅 count stays right.
- **Copy and paste (Schedule):** tap a block to open it, press **Copy**, then tap a time on any day (Day view) or an empty spot (Week view) to paste. Keep pasting; press **Done** on the yellow bar to stop. A copied to-do task is scheduled again on that day (same task); a copied class or event becomes a new item.
- **Repeats (Schedule):** in a block's pop-up pick **Daily, Weekly, Monthly** or **Custom** (every N days/weeks/months, chosen weekdays, optional end date). Repeating blocks show ↻. Dragging one, or its ×, changes only that day. In the pop-up, **Remove** offers *this day only*, *this & all future days* (earlier days stay) or *every day*; name, time, length, note and tag edits apply to the whole series; changing the pattern from a later day starts the new pattern from that day.
- **Month items (Schedule → Month):** tap an item in a day, or in the list under the calendar, to edit it: name, tag, start and end date (a later end date makes it span several days; it shows on each of them, with ↳ on the following days) an optional time instead of All day, and a small note. Esc or Cancel closes it. Timed items appear at their hours on the Day and Week timelines (tap to edit; drag a one-day item to move it); all-day ones stay in the ALL DAY row. A timed item spanning days runs from its start time on the first day to its end time on the last.
- **Notes on events:** the pop-up for a class, social or other event (Day and Week views) has a NOTE field too; tall blocks show the note.
- **Crossed-off to-do tasks clear themselves** a day (24 hours) after you tick them, the next time Home or Schedule loads. Unticking stops the countdown. Tasks on the schedule (placed on a day in Day/Week, or repeating) are never cleared.
- **Ticking a repeating to-do task** marks that one day done: Home's checkbox ticks today, and a block's pop-up has a **Done on [day]** box. The task stays on your list for its other days.
- **Deleting a whiteboard item** waits for the board's 5-second Undo before it's actually removed.
- **The board sizes differ:** the desktop board is 1000×720 and the phone board is 640×840. Items placed on one are kept inside the other's edges.
