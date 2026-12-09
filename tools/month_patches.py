"""Schedule board patches: edit Month items in a pop-up — name, tag, start/end date (span several days)
and an optional time.

Used by build_boards.py for both Schedule.dc.html and ScheduleMobile.dc.html.
Month items gain endDate (null = one day), start / end (minutes, null = all day);
src/bridges/schedule.ts saves them to month_items.end_day / start_min / end_min.

Board state added:
  mEd      the item being edited { id, title, date, endDate, timed, from, to, err }
  mEdKind  its tag (kept apart so the shared tag chips can set it)
"""
import re
import sys


def markup(s, n, sub):
    # Month cells: tapping an item opens the editor (and not just the day).
    s = sub(s, '<span style="display: block; width: 100%; padding: 1px 3px; border-left: 3px solid {{mi.accent}};',
            '<span onClick="{{mi.open}}" title="{{mi.tip}}" style="cursor: pointer; display: block; width: 100%; padding: 1px 3px; border-left: 3px solid {{mi.accent}};', n, 1)
    # The day's list below the month: the item's name and details become a button that opens the editor.
    row = ('                <span style="flex-grow: 1; min-width: 0">\n'
           '                  <span style="display: block; font-size: 14px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{{pi.title}}</span>\n'
           '                  <span style="display: block; font-size: 12px; color: #4A453D">{{pi.sub}}</span>\n'
           '                </span>')
    s = sub(s, row, ('                <button onClick="{{pi.open}}" aria-label="{{pi.openLabel}}" style="flex-grow: 1; min-width: 0; min-height: 36px; padding: 0; border: none; background: transparent; text-align: left; font-family: Karla, sans-serif; color: #2B2A27; cursor: pointer">\n'
                     '                  <span style="display: block; font-size: 14px; font-weight: 700; white-space: nowrap; overflow: hidden; text-overflow: ellipsis">{{pi.title}}</span>\n'
                     '                  <span style="display: block; font-size: 12px; color: #4A453D">{{pi.sub}}</span>\n'
                     '                </button>'), n, 1)
    ghost = '  <sc-if value="{{ghostOn}}" hint-placeholder-val="{{ false }}">'
    s = sub(s, ghost, EDITOR + ghost, n, 1)
    return s


LBL = "display: block; font-size: 12px; font-weight: 700; letter-spacing: 0.06em; color: #6B655A"
FIELD = ("display: block; width: 100%; height: 38px; margin-top: 4px; box-sizing: border-box; border: 1px solid #D8D1C2; border-radius: 3px; "
         "background: #FFFFFF; padding: 0 8px; font-family: Karla, sans-serif; font-size: 14px; font-weight: 400; letter-spacing: 0; color: #2B2A27")

EDITOR = f"""  <sc-if value="{{{{mEdOn}}}}" hint-placeholder-val="{{{{ false }}}}">
    <div onClick="{{{{mEdClose}}}}" style="position: fixed; inset: 0; background: rgba(43, 42, 39, 0.35); display: flex; align-items: center; justify-content: center; padding: 16px; box-sizing: border-box; z-index: 250">
      <div role="dialog" aria-modal="true" aria-label="Edit month item" onClick="{{{{mEdStop}}}}" style="width: 100%; max-width: 380px; max-height: calc(100vh - 32px); overflow-y: auto; background: #FAF8F3; border: 1px solid #2B2A27; border-radius: 4px; box-shadow: 0 16px 40px rgba(43, 42, 39, 0.3); padding: 18px 18px 16px; box-sizing: border-box; color: #2B2A27">
        <div style="display: flex; justify-content: space-between; align-items: baseline; gap: 8px; border-bottom: 1px solid #2B2A27; padding-bottom: 8px">
          <h2 style="margin: 0; font-family: Newsreader, serif; font-weight: 600; font-size: 20px">Edit item</h2>
          <span style="font-size: 12px; color: #6B655A; text-align: right">{{{{mEdSummary}}}}</span>
        </div>
        <label style="{LBL}; margin-top: 12px">NAME
          <input value="{{{{mEdTitle}}}}" onChange="{{{{mEdOnTitle}}}}" maxlength="80" style="{FIELD}; border-style: dashed; border-color: #B8B0A0; background: #FFFDF6">
        </label>
        <label style="{LBL}; margin-top: 12px">NOTE
          <textarea value="{{{{mEdNote}}}}" onChange="{{{{mEdOnNote}}}}" rows="2" maxlength="500" placeholder="Add a small note" style="{FIELD}; height: auto; padding: 8px 10px; border-style: dashed; border-color: #B8B0A0; background: #FFFDF6; font-family: Newsreader, serif; font-size: 15px; resize: vertical"></textarea>
        </label>
        <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 12px">
          <label style="{LBL}">STARTS
            <input type="date" value="{{{{mEdDate}}}}" onChange="{{{{mEdOnDate}}}}" style="{FIELD}">
          </label>
          <label style="{LBL}">ENDS
            <input type="date" min="{{{{mEdDate}}}}" value="{{{{mEdEnd}}}}" onChange="{{{{mEdOnEnd}}}}" style="{FIELD}">
          </label>
        </div>
        <div style="margin-top: 6px; font-size: 13px; color: #4A453D">{{{{mEdSpan}}}}</div>
        <label style="display: flex; align-items: center; gap: 8px; margin-top: 12px; font-size: 14px; cursor: pointer">
          <input type="checkbox" checked="{{{{mEdAllDay}}}}" onChange="{{{{mEdToggleAllDay}}}}" style="width: 18px; height: 18px; margin: 0; accent-color: #2B2A27">All day
        </label>
        <sc-if value="{{{{mEdTimed}}}}" hint-placeholder-val="{{{{ false }}}}">
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 8px; margin-top: 8px">
            <label style="{LBL}">{{{{mEdFromLabel}}}}
              <input type="time" value="{{{{mEdFrom}}}}" onChange="{{{{mEdOnFrom}}}}" style="{FIELD}">
            </label>
            <label style="{LBL}">{{{{mEdToLabel}}}}
              <input type="time" value="{{{{mEdTo}}}}" onChange="{{{{mEdOnTo}}}}" style="{FIELD}">
            </label>
          </div>
        </sc-if>
        <div role="group" aria-label="Tag" style="display: flex; flex-wrap: wrap; gap: 4px; margin-top: 12px">
          <sc-for list="{{{{mEdKinds}}}}" as="kd" hint-placeholder-count="4">
            <button onClick="{{{{kd.pick}}}}" aria-pressed="{{{{kd.on}}}}" style="display: flex; align-items: center; gap: 5px; min-height: 34px; padding: 0 10px; border: 1px solid {{{{kd.border}}}}; border-radius: 999px; background: {{{{kd.bg}}}}; font-family: Karla, sans-serif; font-size: 12px; font-weight: 700; color: #2B2A27; cursor: pointer"><span aria-hidden="true" style="width: 8px; height: 8px; border-radius: 50%; background: {{{{kd.dot}}}}"></span>{{{{kd.label}}}}</button>
          </sc-for>
        </div>
        <sc-if value="{{{{mEdErrOn}}}}" hint-placeholder-val="{{{{ false }}}}"><p role="alert" style="margin: 10px 0 0; font-size: 13px; color: #B5562E">{{{{mEdErr}}}}</p></sc-if>
        <div style="display: flex; align-items: center; gap: 8px; margin-top: 16px">
          <button onClick="{{{{mEdDelete}}}}" style="min-height: 40px; padding: 0 12px; border: 1px solid #C8553D; border-radius: 3px; background: #FFFFFF; color: #B5562E; font-family: Karla, sans-serif; font-size: 13px; font-weight: 700; cursor: pointer">Delete</button>
          <span style="flex-grow: 1"></span>
          <button onClick="{{{{mEdClose}}}}" style="min-height: 40px; padding: 0 12px; border: none; background: transparent; font-family: Karla, sans-serif; font-size: 13px; font-weight: 700; color: #6B655A; text-decoration: underline; cursor: pointer">Cancel</button>
          <button onClick="{{{{mEdSave}}}}" style="min-height: 40px; padding: 0 18px; border: none; border-radius: 3px; background: #2B2A27; color: #FAF8F3; font-family: Karla, sans-serif; font-size: 13px; font-weight: 700; letter-spacing: 0.06em; cursor: pointer">SAVE</button>
        </div>
      </div>
    </div>
  </sc-if>
"""


def logic(s, n, sub):
    # Helpers before their first use (the Day timeline), then the all-day chips on Week/Day.
    s = sub(s, "    const fixed = st.weekItems.filter((b) => b.date === st.cur).map((b) => {", HELPERS + "    const fixed = st.weekItems.filter((b) => b.date === st.cur).map((b) => {", n, 1)
    s = sub(s, "    const monthChips = (ds) => st.monthItems.filter((b) => b.date === ds).map((b) => {",
            "    const monthChips = (ds) => st.monthItems.filter((b) => inSpan(b, ds) && !mSeg(b, ds)).sort(mOrder).map((b) => {", n, 1)
    s = sub(s, "label: b.title + ', ' + kindLabel(b.kind) + ', all day. Open in month view.',",
            "label: b.title + ', ' + kindLabel(b.kind) + ', ' + (b.start == null && mSpan(b) === b.date ? 'all day' : mWhen(b)) + '. Open in month view.',", n, 1)
    # Month cells.
    s = sub(s, "      const evs = st.monthItems.filter((b) => b.date === ds);\n", "      const evs = st.monthItems.filter((b) => inSpan(b, ds)).sort(mOrder);\n", n, 1)
    # (Desktop cells show 3 items, phone cells 1.)
    m = re.search(r"const items = evs\.slice\(0, (\d)\)\.map\(\(b\) => \{ const p = pal\[b\.kind\] \|\| pal\.other; return \{ t: b\.title, bg: p\[0\], accent: p\[1\] \}; \}\);", s)
    if not m: sys.exit(f"[{n}] month cell items patch matched 0x")
    s = sub(s, m.group(0),
            "const items = evs.slice(0, " + m.group(1) + ").map((b) => { const p = pal[b.kind] || pal.other; return { t: (ds !== b.date ? '↳ ' : b.start != null ? tmShort(b.start) + (b.start < 720 ? 'a' : 'p') + ' ' : '') + b.title, bg: p[0], accent: p[1], "
            "tip: b.title + ' · ' + mWhen(b) + (b.note ? ' · ' + b.note : '') + ' · tap to edit', open: (e) => { if (e && e.stopPropagation) e.stopPropagation(); this.setState({ cur: ds, mErr: '' }); openMonthEd(b); } }; });", n, 1)
    # The day's list.
    s = sub(s, "    const mList = st.monthItems.filter((b) => b.date === st.cur).map((b) => { const p = pal[b.kind] || pal.other; return { title: b.title, sub: kindLabel(b.kind),",
            "    const mList = st.monthItems.filter((b) => inSpan(b, st.cur)).sort(mOrder).map((b) => { const p = pal[b.kind] || pal.other; return { title: b.title, sub: kindLabel(b.kind) + ' · ' + mWhen(b) + (b.note ? ' · ✎ ' + b.note : ''), open: () => openMonthEd(b), openLabel: 'Edit ' + b.title + ', ' + mWhen(b) + (b.note ? '. Note: ' + b.note : ''),", n, 1)
    # The editor.
    s = sub(s, "    // ---- week editor\n", EDITOR_LOGIC + "    // ---- week editor\n", n, 1)
    s = sub(s, "      ...edVals,\n", "      ...edVals,\n      ...meVals,\n", n, 1)
    s = timed_and_notes(s, n, sub)
    # Deleting a tag also resets it in the open editor.
    s = sub(s, "mKind: s2.mKind === id ? 'other' : s2.mKind", "mKind: s2.mKind === id ? 'other' : s2.mKind, mEdKind: s2.mEdKind === id ? 'other' : s2.mEdKind", n, 1)
    return s


HELPERS = r"""    // ---- month items can span days (endDate) and have a time (start/end, minutes; null = all day)
    const mSpan = (b) => (b.endDate && b.endDate > b.date ? b.endDate : b.date);
    const inSpan = (b, ds) => b.date <= ds && ds <= mSpan(b);
    const mShortDate = (s) => { const d = parse(s); return MON[d.getMonth()].slice(0, 3) + ' ' + d.getDate(); };
    const mWhen = (b) => mSpan(b) !== b.date
      ? mShortDate(b.date) + (b.start != null ? ', ' + tm(b.start) : '') + ' – ' + mShortDate(mSpan(b)) + (b.end != null ? ', ' + tm(b.end) : '')
      : b.start != null ? tm(b.start) + (b.end != null ? ' – ' + tm(b.end) : '') : 'All day';
    // A timed item's part on day ds as [from, to] minutes, or null when it fills the whole day (then it's in the all-day row).
    // Day 1 runs from the start time, the last day ends at the end time, days in between are all day.
    const mSeg = (b, ds) => { if (b.start == null && b.end == null) return null; const a = ds === b.date && b.start != null ? b.start : 0, z = ds === mSpan(b) && b.end != null ? b.end : 1440; return a <= 0 && z >= 1440 ? null : [a, Math.max(a + 15, z)]; };
    // Multi-day first, then all-day, then by time.
    const mOrder = (a, b) => (Number(mSpan(b) !== b.date) - Number(mSpan(a) !== a.date)) || ((a.start == null ? -1 : a.start) - (b.start == null ? -1 : b.start));
"""

EDITOR_LOGIC = r"""    // ---- month item editor
    const me = st.mEd;
    const setMe = (o) => this.setState({ mEd: { ...this.state.mEd, ...o, err: '' } });
    const openMonthEd = (b) => b && this.setState({ mTagMenu: false, mEdKind: b.kind, mEd: { id: b.id, title: b.title, note: b.note || '', date: b.date, endDate: mSpan(b), timed: b.start != null,
      from: hhmm(b.start != null ? b.start : 540), to: hhmm(b.end != null ? b.end : (b.start != null ? Math.min(1439, b.start + 60) : 600)), err: '' } });
    const meDays = me ? Math.round((parse(me.endDate || me.date) - parse(me.date)) / 86400000) + 1 : 1;
    const meVals = !me ? { mEdOn: false, mEdKinds: [] } : {
      mEdOn: true, mEdTitle: me.title, mEdOnTitle: (e) => setMe({ title: e.target.value }), mEdNote: me.note || '', mEdOnNote: (e) => setMe({ note: e.target.value }),
      mEdDate: me.date, mEdEnd: me.endDate || me.date,
      // Moving the start keeps the length of the span.
      mEdOnDate: (e) => { const v = e.target.value; if (!v) return; const cur = this.state.mEd, len = Math.max(0, Math.round((parse(cur.endDate || cur.date) - parse(cur.date)) / 86400000)); setMe({ date: v, endDate: addDays(v, len) }); },
      mEdOnEnd: (e) => { const v = e.target.value; setMe({ endDate: v && v >= this.state.mEd.date ? v : this.state.mEd.date }); },
      mEdSpan: meDays > 1 ? 'Spans ' + meDays + ' days, ' + longDate(me.date) + ' to ' + longDate(me.endDate) : 'One day · set a later end date to span several days',
      mEdAllDay: !me.timed, mEdTimed: !!me.timed, mEdToggleAllDay: () => setMe({ timed: !this.state.mEd.timed }),
      mEdFrom: me.from, mEdOnFrom: (e) => setMe({ from: e.target.value }), mEdTo: me.to, mEdOnTo: (e) => setMe({ to: e.target.value }),
      mEdFromLabel: meDays > 1 ? 'START TIME (' + mShortDate(me.date).toUpperCase() + ')' : 'FROM', mEdToLabel: meDays > 1 ? 'END TIME (' + mShortDate(me.endDate).toUpperCase() + ')' : 'TO',
      mEdKinds: kindChips(st.mEdKind, 'mEdKind'),
      mEdSummary: mWhen({ date: me.date, endDate: me.endDate, start: me.timed ? toMin(me.from) : null, end: me.timed ? toMin(me.to) : null }),
      mEdErrOn: !!me.err, mEdErr: me.err || '',
      mEdClose: () => this.setState({ mEd: null }), mEdStop: (e) => { if (e && e.stopPropagation) e.stopPropagation(); },
      mEdDelete: () => this.setState({ monthItems: this.state.monthItems.filter((x) => x.id !== me.id), mEd: null }),
      mEdSave: () => {
        const cur = this.state.mEd, title = (cur.title || '').trim(), multi = !!cur.endDate && cur.endDate > cur.date;
        const fail = (err) => this.setState({ mEd: { ...cur, err } });
        if (!title) return fail('Give it a name first.');
        if (cur.endDate && cur.endDate < cur.date) return fail('The end date needs to be on or after the start date.');
        let start = null, end = null;
        if (cur.timed) {
          start = toMin(cur.from); end = toMin(cur.to);
          if (isNaN(start) || isNaN(end)) return fail('Pick a start and end time, or tick All day.');
          if (!multi && end <= start) return fail('End time needs to be after the start time.');
        }
        if (this.state.notesOff && (cur.note || '').trim()) return fail('Notes aren’t set up on the server yet: run the item notes migration in Supabase (see README).');
        if (this.state.monthExtOff && (multi || cur.timed)) return fail('Spanning days and times aren’t set up on the server yet: run the month_items migration in Supabase (see README). Name, tag and date changes still save.');
        this.setState({ mEd: null, cur: cur.date, monthItems: this.state.monthItems.map((x) => (x.id === cur.id ? { ...x, title, note: (cur.note || '').trim(), kind: this.state.mEdKind || x.kind, date: cur.date, endDate: multi ? cur.endDate : null, start, end } : x)) });
      }
    };
"""


def timed_and_notes(s, n, sub):
    """Timed Month items on the Day/Week timelines; notes on events (week items)."""
    s = sub(s, "    const allBlocks = fixed.concat(repBlocks).concat(dayBlocks.map(", DAY_MONTH + "    const allBlocks = fixed.concat(repBlocks).concat(monthBlocks).concat(dayBlocks.map(", n, 1)
    s = sub(s, "    const weekDays = [0, 1, 2, 3, 4, 5, 6].map((i) => {\n", WEEK_MONTH + "    const weekDays = [0, 1, 2, 3, 4, 5, 6].map((i) => {\n", n, 1)
    s = sub(s, ".concat(weekReps.filter((b) => b.date === ds)).map((b) => {", ".concat(weekReps.filter((b) => b.date === ds)).concat(weekMonth.filter((b) => b.date === ds)).map((b) => {", n, 1)
    s = sub(s, "const d = { id: b.id, src: b.src, rid: b.rid,", "const d = { id: b.id, src: b.src, rid: b.rid, mid: b.mid, single: b.single,", n, 1)
    s = sub(s, "            if (d.src === 'repeat') {",
            "            if (d.src === 'month') { this.setState({ wDrag: null }); if (!d.single) return; return this.setState({ monthItems: this.state.monthItems.map((x) => (x.id === d.mid ? { ...x, date: g.date, endDate: null, start: g.start, end: Math.min(1439, g.start + d.dur) } : x)) }); }\n"
            "            if (d.src === 'repeat') {", n, 1)
    s = sub(s, "if (b.src === 'repeat') return openRepEd(b.rid, ds);", "if (b.src === 'month') return openMonthEd(st.monthItems.find((x) => x.id === b.mid)); if (b.src === 'repeat') return openRepEd(b.rid, ds);", n, 1)
    # Notes on events: shown on tall blocks, edited in the pop-up.
    s = sub(s, "      tip: '', label: b.title + ', ' + tm(b.start) + ' to ' + tm(b.start + b.dur),\n",
            "      tip: '', label: b.title + ', ' + tm(b.start) + ' to ' + tm(b.start + b.dur) + (b.note ? '. Note: ' + b.note : ''),\n"
            "      noteOn: !!b.note && minToPx(b.start + b.dur) - minToPx(b.start) >= 58, note: b.note || '',\n", n, 1)
    s = sub(s, "kind: cur.kind, note: '', err: '' } }); } }", "kind: cur.kind, note: cur.note || '', err: '' } }); } }", n, 1)
    s = sub(s, "note: b.src === 'task' ? ((taskById(b.taskId) || {}).note || '') : '', err: '' } }); } }; });",
            "note: b.src === 'task' ? ((taskById(b.taskId) || {}).note || '') : (b.note || ''), err: '' } }); } }; });", n, 1)
    s = sub(s, "edNoteOn: !!ed && (ed.mode === 'task' || (ed.mode === 'repeat' && !!ed.taskId)),",
            "edNoteOn: !!ed && (ed.mode === 'task' || ed.mode === 'item' || ed.mode === 'new' || (ed.mode === 'repeat' && !!ed.taskId)),", n, 1)
    s = sub(s, "        if (ed.mode === 'new') return this.setState({ weekItems: st.weekItems.concat([{ id: 'w' + Date.now(), date: ed.date, start: s0, dur: e0 - s0, title, kind: ed.kind }]),",
            "        if ((ed.mode === 'new' || ed.mode === 'item') && this.state.notesOff && (ed.note || '').trim()) return setEd({ err: 'Notes aren’t set up on the server yet: run the item notes migration in Supabase (see README).' });\n"
            "        if (ed.mode === 'new') return this.setState({ weekItems: st.weekItems.concat([{ id: 'w' + Date.now(), date: ed.date, start: s0, dur: e0 - s0, title, kind: ed.kind, note: (ed.note || '').trim() }]),", n, 1)
    s = sub(s, "        if (ed.mode === 'item') return this.setState({ weekItems: st.weekItems.map((b) => b.id === ed.id ? { ...b, title, start: s0, dur: e0 - s0, kind: ed.kind } : b),",
            "        if (ed.mode === 'item') return this.setState({ weekItems: st.weekItems.map((b) => b.id === ed.id ? { ...b, title, start: s0, dur: e0 - s0, kind: ed.kind, note: (ed.note || '').trim() } : b),", n, 1)
    return s


DAY_MONTH = r"""    // Timed Month items on the Day timeline (tap to edit; a one-day item can be dragged to a new time).
    const monthBlocks = st.monthItems.filter((b) => inSpan(b, st.cur) && mSeg(b, st.cur)).map((b) => {
      const [a, z] = mSeg(b, st.cur), len = z - a, p = pal[b.kind] || pal.other, key = 'm:' + b.id, single = mSpan(b) === b.date;
      const mv = st.repMove && st.repMove.key === key, s0 = mv ? st.repMove.start : a;
      return {
        title: b.title, time: (single ? tm(s0) + '–' + tm(Math.min(1439, s0 + len)) : mWhen(b)) + ' · ' + kindLabel(b.kind), start: s0, dur: len,
        top: minToPx(Math.max(START, s0)), h: Math.max(22, minToPx(Math.min(END, s0 + len)) - minToPx(Math.max(START, s0))),
        bg: p[0], accent: p[1], border: p[2], z: mv ? 20 : 5, shadow: mv ? '0 8px 18px rgba(43, 42, 39, 0.22)' : 'none', cursor: single ? (mv ? 'grabbing' : 'grab') : 'pointer', tip: '',
        noteOn: !!b.note && minToPx(Math.min(END, a + len)) - minToPx(Math.max(START, a)) >= 58, note: b.note || '',
        removable: true, removeLabel: 'Delete ' + b.title,
        remove: (e) => { if (e && e.stopPropagation) e.stopPropagation(); this.setState({ monthItems: this.state.monthItems.filter((x) => x.id !== b.id) }); },
        label: b.title + ', ' + mWhen(b) + (b.note ? '. Note: ' + b.note : '') + '. Tap to edit.',
        down: (e) => { if (e.target.closest && e.target.closest('button')) return; const g = gridEl(); if (!g) return; if (e.currentTarget.setPointerCapture) e.currentTarget.setPointerCapture(e.pointerId); this.bd = { id: key, sy: e.clientY, start: a, rect: g.getBoundingClientRect() }; if (single) this.setState({ repMove: { key, start: a } }); },
        move: (e) => { const d = this.bd; if (!single || !d || d.id !== key) return; const ns = Math.max(START, Math.min(END - len, Math.round((d.start + (e.clientY - d.sy) / d.rect.height * TOTAL) / SNAP) * SNAP)); this.setState({ repMove: { key, start: ns } }); },
        up: () => { const d = this.bd; if (!d || d.id !== key) return; this.bd = null; const rm = this.state.repMove, ns = rm && rm.key === key ? rm.start : d.start; this.setState({ repMove: null });
          if (ns === d.start) return openMonthEd(b);
          this.setState({ monthItems: this.state.monthItems.map((x) => (x.id === b.id ? { ...x, start: ns, end: Math.min(1439, ns + len) } : x)) }); }
      };
    });
"""

WEEK_MONTH = r"""    const weekMonth = [0, 1, 2, 3, 4, 5, 6].flatMap((i) => { const ds = addDays(weekStart, i); return st.monthItems.filter((b) => inSpan(b, ds) && mSeg(b, ds)).map((b) => {
      const [a, z] = mSeg(b, ds);
      return { id: 'm:' + b.id + ':' + ds, src: 'month', mid: b.id, single: mSpan(b) === b.date, date: ds, start: a, dur: z - a, title: b.title, name: b.title + ' (' + mWhen(b) + ')', kind: b.kind };
    }); }).map((b) => st.wDrag && st.wDrag.id === b.id ? { ...b, date: st.wDrag.date, start: st.wDrag.start } : b);
"""
