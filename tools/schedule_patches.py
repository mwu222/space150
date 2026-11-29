"""Schedule board patches: copy/paste and repeating entries.

Used by build_boards.py for both Schedule.dc.html and ScheduleMobile.dc.html.
The date rules live in src/lib/repeat.ts (imported by the patched logic as R);
src/bridges/schedule.ts saves `repeats` to the repeat_rules table.

Board state added:
  repeats  [{ id, taskId, title, kind, dur, startDate, start, unit, every, weekdays, endDate, skip, doneDays }]
  clip     the copied block, pasted by tapping a time (Day) or an empty spot (Week)
  repMove  a repeat block being dragged on the Day view
  ed.rid / ed.rep   the series being edited / the editor's Repeat choice
"""


def markup(s, n, sub):
    # The pop-up scrolls when the Repeat section makes it taller than the screen.
    s = sub(s, 'role="dialog" aria-modal="true" aria-label="{{edHeading}}" onClick="{{edStop}}" style="width: 100%; max-width: 380px;',
            'role="dialog" aria-modal="true" aria-label="{{edHeading}}" onClick="{{edStop}}" style="width: 100%; max-width: 380px; max-height: calc(100vh - 32px); overflow-y: auto;', n, 1)

    # Banner while something is copied, and a note if repeats can't be saved yet.
    day = '      <sc-if value="{{isDay}}" hint-placeholder-val="{{ true }}">'
    s = sub(s, day, BANNER + day, n, 1)

    # Editor: Repeat, Done (per day), Remove (for a series) before the to-do picker; Copy in the button row.
    todo = '        <sc-if value="{{edTodoOn}}" hint-placeholder-val="{{ false }}">'
    s = sub(s, todo, EDITOR + todo, n, 1)
    row = '          <span style="flex-grow: 1"></span>\n          <button onClick="{{edClose}}"'
    s = sub(s, row, COPY + row, n, 1)
    return s


PILL = ("min-height: 32px; padding: 0 11px; border: 1px solid {{rp.border}}; border-radius: 999px; background: {{rp.bg}}; "
        "font-family: Karla, sans-serif; font-size: 12px; font-weight: 700; color: #2B2A27; cursor: pointer")
RED = ("min-height: 34px; padding: 0 10px; border: 1px solid #C8553D; border-radius: 3px; background: #FFFFFF; color: #B5562E; "
       "font-family: Karla, sans-serif; font-size: 12px; font-weight: 700; cursor: pointer")
FIELD = ("height: 32px; box-sizing: border-box; border: 1px solid #D8D1C2; border-radius: 3px; background: #FFFFFF; padding: 0 8px; "
         "font-family: Karla, sans-serif; font-size: 14px; color: #2B2A27")
LINK = ("min-height: 30px; padding: 0 6px; border: none; background: transparent; font-family: Karla, sans-serif; font-size: 12px; "
        "font-weight: 700; color: #6B655A; text-decoration: underline; cursor: pointer")

BANNER = f"""      <sc-if value="{{{{clipOn}}}}" hint-placeholder-val="{{{{ false }}}}">
        <div role="status" style="display: flex; flex-wrap: wrap; align-items: center; justify-content: space-between; gap: 8px; margin-top: 12px; padding: 8px 10px; background: #FBF3D9; border: 1px solid #EADBA8; border-radius: 3px; font-size: 13px">
          <span>{{{{clipText}}}}</span>
          <button onClick="{{{{clipDone}}}}" style="{LINK}">Done</button>
        </div>
      </sc-if>
      <sc-if value="{{{{repErrOn}}}}" hint-placeholder-val="{{{{ false }}}}"><p role="alert" style="margin: 12px 0 0; font-size: 13px; color: #B5562E">{{{{repErr}}}}</p></sc-if>
"""

EDITOR = f"""        <sc-if value="{{{{edRepOn}}}}" hint-placeholder-val="{{{{ true }}}}">
          <div style="margin-top: 12px">
            <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.06em; color: #6B655A">REPEAT</div>
            <div role="group" aria-label="Repeat" style="display: flex; flex-wrap: wrap; gap: 4px; margin-top: 6px">
              <sc-for list="{{{{edRepPresets}}}}" as="rp" hint-placeholder-count="5">
                <button onClick="{{{{rp.pick}}}}" aria-pressed="{{{{rp.on}}}}" style="{PILL}">{{{{rp.label}}}}</button>
              </sc-for>
            </div>
            <sc-if value="{{{{edRepCustom}}}}" hint-placeholder-val="{{{{ false }}}}">
              <div style="display: flex; align-items: center; gap: 6px; margin-top: 8px; font-size: 14px">
                <span>Every</span>
                <input aria-label="Repeat every" type="number" min="1" max="99" value="{{{{edRepEvery}}}}" onChange="{{{{edRepOnEvery}}}}" style="{FIELD}; width: 60px">
                <select aria-label="Repeat unit" value="{{{{edRepUnit}}}}" onChange="{{{{edRepOnUnit}}}}" style="{FIELD}">
                  <option value="day">{{{{edRepDayWord}}}}</option>
                  <option value="week">{{{{edRepWeekWord}}}}</option>
                  <option value="month">{{{{edRepMonthWord}}}}</option>
                </select>
              </div>
              <sc-if value="{{{{edRepWeekdaysOn}}}}" hint-placeholder-val="{{{{ false }}}}">
                <div role="group" aria-label="Repeat on" style="display: flex; flex-wrap: wrap; gap: 4px; margin-top: 8px">
                  <sc-for list="{{{{edRepDays}}}}" as="rp" hint-placeholder-count="7">
                    <button onClick="{{{{rp.pick}}}}" aria-pressed="{{{{rp.on}}}}" aria-label="{{{{rp.aria}}}}" style="{PILL}; min-width: 36px; padding: 0 6px">{{{{rp.label}}}}</button>
                  </sc-for>
                </div>
              </sc-if>
            </sc-if>
            <sc-if value="{{{{edRepEndOn}}}}" hint-placeholder-val="{{{{ false }}}}">
              <div style="display: flex; flex-wrap: wrap; align-items: center; gap: 6px; margin-top: 8px; font-size: 14px">
                <label for="edrepend">Ends</label>
                <input id="edrepend" type="date" min="{{{{edRepMin}}}}" value="{{{{edRepEnd}}}}" onChange="{{{{edRepOnEnd}}}}" style="{FIELD}">
                <sc-if value="{{{{edRepEndSet}}}}" hint-placeholder-val="{{{{ false }}}}"><button onClick="{{{{edRepNoEnd}}}}" style="{LINK}">Never ends</button></sc-if>
                <sc-if value="{{{{edRepEndUnset}}}}" hint-placeholder-val="{{{{ true }}}}"><span style="font-size: 13px; color: #6B655A">Never</span></sc-if>
              </div>
              <div style="margin-top: 6px; font-size: 13px; color: #6B655A">{{{{edRepSummary}}}}</div>
            </sc-if>
            <sc-if value="{{{{edRepSeriesNote}}}}" hint-placeholder-val="{{{{ false }}}}"><div style="margin-top: 4px; font-size: 12px; color: #6B655A">Name, time, length, note and tag changes apply to every day in this series.</div></sc-if>
          </div>
        </sc-if>
        <sc-if value="{{{{edDoneOn}}}}" hint-placeholder-val="{{{{ false }}}}">
          <label style="display: flex; align-items: flex-start; gap: 8px; margin-top: 12px; font-size: 14px; cursor: pointer">
            <input type="checkbox" checked="{{{{edDone}}}}" onChange="{{{{edToggleDone}}}}" style="width: 18px; height: 18px; margin: 1px 0 0; accent-color: #2B2A27">
            <span>{{{{edDoneLabel}}}}<span style="display: block; font-size: 12px; color: #6B655A">Only this day. Other days stay as they are.</span></span>
          </label>
        </sc-if>
        <sc-if value="{{{{edRemoveOn}}}}" hint-placeholder-val="{{{{ false }}}}">
          <div style="margin-top: 12px">
            <div style="font-size: 12px; font-weight: 700; letter-spacing: 0.06em; color: #6B655A">REMOVE</div>
            <div style="display: flex; flex-wrap: wrap; gap: 6px; margin-top: 6px">
              <button onClick="{{{{edRemDay}}}}" style="{RED}">This day only</button>
              <button onClick="{{{{edRemFuture}}}}" style="{RED}">This &amp; all future days</button>
              <button onClick="{{{{edRemAll}}}}" style="{RED}">Every day</button>
            </div>
          </div>
        </sc-if>
"""

COPY = """          <sc-if value="{{edCopyOn}}" hint-placeholder-val="{{ false }}">
            <button onClick="{{edCopy}}" style="min-height: 40px; padding: 0 12px; border: 1px solid #2B2A27; border-radius: 3px; background: #FFFFFF; color: #2B2A27; font-family: Karla, sans-serif; font-size: 13px; font-weight: 700; cursor: pointer">Copy</button>
          </sc-if>
"""


def logic(s, n, sub):
    s = sub(s, 'import { DCLogic } from "../runtime/dc";', 'import { DCLogic } from "../runtime/dc";\nimport * as R from "../lib/repeat";', n, 1)
    s = sub(s, "      customTags: [], hiddenKinds: [], tagDraft: null, tagErr: '',", "      customTags: [], hiddenKinds: [], tagDraft: null, tagErr: '', repeats: [], clip: null, repMove: null,", n, 1)

    # Repeating tasks don't sit in the to-do tray (they're scheduled by their repeat).
    s = sub(s, "const trayFor = (ds) => tasks.filter((t) => !t.done && !placedIds.has(t.id) &&",
            "const trayFor = (ds) => tasks.filter((t) => !t.done && !placedIds.has(t.id) && !repeatingTask(t.id) &&", n, 1)

    # Helpers, right after durOf.
    s = sub(s, "    const durOf = (t) => t.mins || 30;\n", "    const durOf = (t) => t.mins || 30;\n" + HELPERS, n, 1)

    # Done is per day for repeating tasks.
    s = sub(s, "return { ...b, title: t.title, dur: durOf(t), done: t.done, kind: t.kind }; }).sort((a, b) => a.start - b.start);",
            "return { ...b, title: t.title, dur: durOf(t), done: doneOn(t, b.date), kind: t.kind }; }).sort((a, b) => a.start - b.start);", n, 1)
    s = sub(s, "name: t.title, title: (t.done ? '✓ ' : '') + t.title, kind: t.done ? 'done' : (t.kind && pal[t.kind] ? t.kind : 'task') }; });",
            "name: t.title, title: (doneOn(t, b.date) ? '✓ ' : '') + t.title, kind: doneOn(t, b.date) ? 'done' : (t.kind && pal[t.kind] ? t.kind : 'task') }; });", n, 1)

    # Day view: tapping a class/event (without dragging it) opens the editor, as on the Week view.
    s = sub(s, "      up: () => { if (this.bd && this.bd.id === b.id) { this.bd = null; this.setState({ movingId: null }); } }\n",
            "      up: () => { const d = this.bd; if (d && d.id === b.id) { this.bd = null; this.setState({ movingId: null }); const cur = this.state.weekItems.find((x) => x.id === b.id); "
            "if (cur && cur.start === d.start) this.setState({ ed: { mode: 'item', id: cur.id, date: cur.date, title: cur.title, from: hhmm(cur.start), to: hhmm(cur.start + cur.dur), kind: cur.kind, note: '', err: '' } }); } }\n", n, 1)
    # Day view: repeat blocks join the timeline.
    s = sub(s, "    fixed.forEach((f) => { if (f.start < START) f.top = 0; });\n", "    fixed.forEach((f) => { if (f.start < START) f.top = 0; });\n" + DAY_BLOCKS, n, 1)
    s = sub(s, "const allBlocks = fixed.concat(dayBlocks.map(", "const allBlocks = fixed.concat(repBlocks).concat(dayBlocks.map(", n, 1)

    # Week view: repeat blocks per day (they follow the pointer while dragged, like the others).
    s = sub(s, "    const weekDays = [0, 1, 2, 3, 4, 5, 6].map((i) => {\n", WEEK_REPS + "    const weekDays = [0, 1, 2, 3, 4, 5, 6].map((i) => {\n", n, 1)
    s = sub(s, ".map((b) => ({ ...b, src: 'item', name: b.title })).concat(tb).map((b) => {",
            ".map((b) => ({ ...b, src: 'item', name: b.title })).concat(tb).concat(weekReps.filter((b) => b.date === ds)).map((b) => {", n, 1)
    s = sub(s, "const d = { id: b.id, src: b.src, taskId: b.taskId, dur: b.dur,", "const d = { id: b.id, src: b.src, rid: b.rid, taskId: b.taskId, dur: b.dur,", n, 1)
    s = sub(s, "            if (d.src === 'item') this.setState({ wDrag: null, weekItems:",
            "            if (d.src === 'repeat') { this.setState({ wDrag: null }); return moveOcc(d.rid, d.date, g.date, g.start); }\n            if (d.src === 'item') this.setState({ wDrag: null, weekItems:", n, 1)
    s = sub(s, "if (this.wJustDragged) return; this.setState({ ed: { mode: b.src, id: b.id,",
            "if (this.wJustDragged) return; if (b.src === 'repeat') return openRepEd(b.rid, ds); this.setState({ ed: { mode: b.src, id: b.id,", n, 1)
    # Week: tapping an empty spot pastes while something is copied.
    s = sub(s, "this.setState({ ed: { mode: 'new', date: ds, title: '', from: hhmm(m),", "if (this.state.clip) return pasteAt(ds, m); this.setState({ ed: { mode: 'new', date: ds, title: '', from: hhmm(m),", n, 1)

    # Deleting a tag turns repeats using it into "Other", like other items.
    s = sub(s, "weekItems: fix(s2.weekItems), monthItems: fix(s2.monthItems), tasks:", "weekItems: fix(s2.weekItems), monthItems: fix(s2.monthItems), repeats: fix(s2.repeats || []), tasks:", n, 1)

    # Editor.
    s = sub(s, "pick: () => key ? this.setState({ [key]: id }) : this.setState({ ed: { ...this.state.ed, kind: on && this.state.ed.mode === 'task' ? 'task' : id } }),",
            "pick: () => key ? this.setState({ [key]: id }) : this.setState({ ed: { ...this.state.ed, kind: on && (this.state.ed.mode === 'task' || (this.state.ed.mode === 'repeat' && this.state.ed.taskId)) ? 'task' : id } }),", n, 1)
    s = sub(s, "      edNoteOn: !!ed && ed.mode === 'task',", "      edNoteOn: !!ed && (ed.mode === 'task' || (ed.mode === 'repeat' && !!ed.taskId)),", n, 1)
    s = sub(s, "edHeading: !ed ? '' : ed.mode === 'new' ? 'Add to your week' : ed.mode === 'task' ? 'Edit to-do task' : 'Edit item',",
            "edHeading: !ed ? '' : ed.mode === 'new' ? 'Add to your week' : ed.mode === 'repeat' ? (ed.taskId ? 'Edit repeating task' : 'Edit repeating item') : ed.mode === 'task' ? 'Edit to-do task' : 'Edit item',", n, 1)
    s = sub(s, "      edDate: ed ? longDate(ed.date) : '',", "      edDate: ed ? longDate(ed.date) + (edRule ? ' · ↻ ' + R.describe(edRule) : '') : '',\n" + ED_VALS, n, 1)
    s = sub(s, "      edCanDelete: !!ed && ed.mode !== 'new',", "      edCanDelete: !!ed && ed.mode !== 'new' && ed.mode !== 'repeat',", n, 1)
    s = sub(s, "        if (e0 <= s0) return setEd({ err: 'End time needs to be after the start time.' });\n",
            "        if (e0 <= s0) return setEd({ err: 'End time needs to be after the start time.' });\n" + SAVE, n, 1)
    s = sub(s, "    const edMins = ed ? toMin(ed.to) - toMin(ed.from) : 0;\n", "    const edMins = ed ? toMin(ed.to) - toMin(ed.from) : 0;\n" + ED_PREP, n, 1)

    # Day view: tap a time to paste.
    s = sub(s, "gridCursor: selTaskObj ? 'copy' : 'default', gridBg: selTaskObj ? '#FFFDF4' : 'transparent',",
            "gridCursor: selTaskObj || st.clip ? 'copy' : 'default', gridBg: selTaskObj || st.clip ? '#FFFDF4' : 'transparent',", n, 1)
    s = sub(s, "gridClick: (e) => { if (!selTaskObj) return;",
            "gridClick: (e) => { if (!selTaskObj) { if (st.clip && !(e.target.closest && e.target.closest('[data-block]'))) { const r = e.currentTarget.getBoundingClientRect(); pasteAt(st.cur, snap(fromY(e.clientY, r))); } return; }", n, 1)
    s = sub(s, "      ...edVals,\n", "      ...edVals,\n" + CLIP_VALS, n, 1)
    return s


HELPERS = r"""    // ---- repeats (src/lib/repeat.ts) and copy/paste
    const reps = st.repeats || [];
    const repeatingTask = (id) => reps.some((r) => r.taskId === id);
    const doneOn = (t, ds) => R.isDoneOn(t, ds, reps);
    // A repeat lands on a day unless it's a task that was also placed there by hand (the placement wins).
    const repOn = (ds) => reps.filter((r) => R.occursOn(r, ds) && (!r.taskId || (taskById(r.taskId) && !st.dayPlan.some((b) => b.taskId === r.taskId && b.date === ds))));
    const repDur = (r) => { const t = r.taskId ? taskById(r.taskId) : null; return t ? durOf(t) : r.dur; };
    const repName = (r) => { const t = r.taskId ? taskById(r.taskId) : null; return t ? t.title : r.title; };
    // Move one day of a series: leave it out of the series and put a one-off copy where it was dropped.
    const moveOcc = (rid, from, to, start) => {
      const s2 = this.state, r = (s2.repeats || []).find((x) => x.id === rid); if (!r) return;
      const patch = { repeats: R.skipDay(s2.repeats, rid, from) };
      if (r.taskId) patch.dayPlan = s2.dayPlan.filter((b) => !(b.taskId === r.taskId && b.date === to)).concat([{ id: 'p' + r.taskId + '-' + Date.now(), date: to, start, taskId: r.taskId }]);
      else patch.weekItems = s2.weekItems.concat([{ id: 'w' + Date.now(), date: to, start, dur: r.dur, title: r.title, kind: r.kind }]);
      this.setState(patch);
    };
    const openRepEd = (rid, ds) => {
      const r = reps.find((x) => x.id === rid); if (!r) return;
      const t = r.taskId ? taskById(r.taskId) : null;
      this.setState({ ed: { mode: 'repeat', rid, taskId: r.taskId, date: ds, title: repName(r), from: hhmm(r.start), to: hhmm(r.start + repDur(r)), kind: t ? (t.kind || 'task') : r.kind, note: t ? t.note || '' : '', err: '', rep: R.draftOf(r) } });
    };
    // Paste the copied block: a to-do task is scheduled again on that day; an item is duplicated.
    const pasteAt = (ds, start) => {
      const s2 = this.state, c = s2.clip; if (!c) return;
      const s3 = Math.max(START, Math.min(Math.round(start / SNAP) * SNAP, END - c.dur));
      if (c.taskId != null) { if (!taskById(c.taskId)) return this.setState({ clip: null }); this.setState({ dayPlan: s2.dayPlan.filter((b) => !(b.taskId === c.taskId && b.date === ds)).concat([{ id: 'p' + c.taskId + '-' + Date.now(), date: ds, start: s3, taskId: c.taskId }]) }); }
      else this.setState({ weekItems: s2.weekItems.concat([{ id: 'w' + Date.now(), date: ds, start: s3, dur: c.dur, title: c.title, kind: c.kind }]) });
    };
"""

DAY_BLOCKS = r"""    const repBlocks = repOn(st.cur).map((r) => {
      const key = 'r:' + r.id, t = r.taskId ? taskById(r.taskId) : null, d0 = repDur(r), name = repName(r);
      const mv = st.repMove && st.repMove.key === key, start = mv ? st.repMove.start : r.start, done = !!t && doneOn(t, st.cur);
      const p = t ? taskPal({ ...t, done }) : (pal[r.kind] || pal.other);
      return {
        title: (done ? '✓ ' : '') + '↻ ' + name, time: tm(start) + '–' + tm(start + d0) + ' · ' + (t ? (taskTag(t) ? taskTag(t) + ' · ' : '') : kindLabel(r.kind) + ' · ') + R.describe(r),
        start, dur: d0, top: minToPx(start), h: Math.max(22, minToPx(Math.min(END, start + d0)) - minToPx(start)), bg: p[0], accent: p[1], border: p[2],
        z: mv ? 20 : 6, shadow: mv ? '0 8px 18px rgba(43, 42, 39, 0.22)' : 'none', cursor: mv ? 'grabbing' : 'grab', tip: '',
        noteOn: !!(t && t.note) && minToPx(start + d0) - minToPx(start) >= 58, note: t ? t.note || '' : '',
        removable: true, removeLabel: 'Skip ' + name + ' on this day',
        remove: (e) => { if (e && e.stopPropagation) e.stopPropagation(); this.setState({ repeats: R.skipDay(this.state.repeats || [], r.id, st.cur) }); },
        label: name + ', ' + tm(start) + ' to ' + tm(start + d0) + ', repeats ' + R.describe(r).toLowerCase() + (done ? ', done this day' : ''),
        down: (e) => { if (e.target.closest && e.target.closest('button')) return; const g = gridEl(); if (!g) return; if (e.currentTarget.setPointerCapture) e.currentTarget.setPointerCapture(e.pointerId); this.bd = { id: key, sy: e.clientY, start: r.start, rect: g.getBoundingClientRect() }; this.setState({ repMove: { key, start: r.start } }); },
        move: (e) => { const d = this.bd; if (!d || d.id !== key) return; const delta = (e.clientY - d.sy) / d.rect.height * TOTAL; const ns = Math.max(START, Math.min(END - d0, Math.round((d.start + delta) / SNAP) * SNAP)); this.setState({ repMove: { key, start: ns } }); },
        up: () => { const d = this.bd; if (!d || d.id !== key) return; this.bd = null; const ns = this.state.repMove ? this.state.repMove.start : d.start; this.setState({ repMove: null }); if (ns === d.start) openRepEd(r.id, st.cur); else moveOcc(r.id, st.cur, st.cur, ns); }
      };
    });
"""

WEEK_REPS = r"""    const weekReps = [0, 1, 2, 3, 4, 5, 6].flatMap((i) => { const ds = addDays(weekStart, i); return repOn(ds).map((r) => {
      const t = r.taskId ? taskById(r.taskId) : null, done = !!t && doneOn(t, ds), name = repName(r);
      return { id: 'r:' + r.id + ':' + ds, src: 'repeat', rid: r.id, taskId: r.taskId, date: ds, start: r.start, dur: repDur(r), name: name + ' (repeats ' + R.describe(r).toLowerCase() + ')', title: (done ? '✓ ' : '') + '↻ ' + name,
        kind: t ? (done ? 'done' : (t.kind && pal[t.kind] ? t.kind : 'task')) : r.kind };
    }); }).map((b) => st.wDrag && st.wDrag.id === b.id ? { ...b, date: st.wDrag.date, start: st.wDrag.start } : b);
"""

ED_PREP = r"""    const edRule = ed && ed.mode === 'repeat' ? reps.find((r) => r.id === ed.rid) || null : null;
    const edRep = ed ? (ed.rep || R.draftOf(null)) : null;
    const edAnchor = edRule ? edRule.startDate : ed ? ed.date : '';
    const setRep = (o) => { const cur = this.state.ed; this.setState({ ed: { ...cur, rep: { ...(cur.rep || R.draftOf(null)), ...o }, err: '' } }); };
    const edTaskObj = ed && ed.taskId != null ? taskById(ed.taskId) : null;
    const closeEd = { ed: null, tagDraft: null, tagErr: '' };
"""

ED_VALS = r"""      edRepOn: !!ed,
      edRepPresets: !ed ? [] : [['none', 'Never'], ['daily', 'Daily'], ['weekly', 'Weekly'], ['monthly', 'Monthly'], ['custom', 'Custom']].map(([id, label]) => { const on = edRep.preset === id; return { label, on, bg: on ? '#FBF3D9' : '#FFFFFF', border: on ? '#2B2A27' : '#D8D1C2',
        pick: () => setRep({ preset: id, ...(id === 'custom' && !(edRep.weekdays || []).length ? { weekdays: [new Date(edAnchor + 'T12:00:00').getDay()] } : {}) }) }; }),
      edRepCustom: !!ed && edRep.preset === 'custom', edRepEvery: ed ? String(edRep.every) : '1', edRepOnEvery: (e) => setRep({ every: e.target.value }),
      edRepUnit: ed ? edRep.unit : 'week', edRepOnUnit: (e) => setRep({ unit: e.target.value }),
      edRepDayWord: ed && Number(edRep.every) === 1 ? 'day' : 'days', edRepWeekWord: ed && Number(edRep.every) === 1 ? 'week' : 'weeks', edRepMonthWord: ed && Number(edRep.every) === 1 ? 'month' : 'months',
      edRepWeekdaysOn: !!ed && edRep.preset === 'custom' && edRep.unit === 'week',
      edRepDays: !ed ? [] : DOW.map((d, i) => { const on = (edRep.weekdays || []).includes(i); return { label: d.slice(0, 2), aria: DOWL[i], on, bg: on ? '#FBF3D9' : '#FFFFFF', border: on ? '#2B2A27' : '#D8D1C2',
        pick: () => setRep({ weekdays: on ? edRep.weekdays.filter((x) => x !== i) : (edRep.weekdays || []).concat([i]) }) }; }),
      edRepEndOn: !!ed && edRep.preset !== 'none', edRepMin: ed ? ed.date : '', edRepEnd: ed ? edRep.endDate || '' : '', edRepOnEnd: (e) => setRep({ endDate: e.target.value }),
      edRepEndSet: !!(ed && edRep.endDate), edRepEndUnset: !(ed && edRep.endDate), edRepNoEnd: () => setRep({ endDate: '' }),
      edRepSummary: (() => { if (!ed) return ''; const pt = R.patternFor(edRep, edAnchor); return pt ? R.describe({ ...pt, startDate: edAnchor }) + ', from ' + longDate(edAnchor) : ''; })(),
      edRepSeriesNote: !!edRule,
      edDoneOn: !!ed && !!edTaskObj && (ed.mode === 'repeat' || (ed.mode === 'task' && repeatingTask(ed.taskId))),
      edDone: !!ed && !!edTaskObj && doneOn(edTaskObj, ed.date), edDoneLabel: ed ? 'Done on ' + longDate(ed.date) : '',
      edToggleDone: () => { const cur = this.state.ed; if (!cur) return; this.setState({ repeats: R.toggleDone(this.state.repeats || [], cur.taskId, cur.date) }); },
      edRemoveOn: !!edRule,
      edRemDay: () => { if (edRule) this.setState({ repeats: R.skipDay(this.state.repeats || [], edRule.id, ed.date), ...closeEd }); },
      edRemFuture: () => { if (edRule) this.setState({ repeats: R.endFrom(this.state.repeats || [], edRule.id, ed.date), ...closeEd }); },
      edRemAll: () => { if (edRule) this.setState({ repeats: (this.state.repeats || []).filter((r) => r.id !== edRule.id), ...closeEd }); },
      edCopyOn: !!ed && ed.mode !== 'new',
      edCopy: () => { const cur = this.state.ed; if (!cur) return; const s0 = toMin(cur.from), d = Math.max(5, toMin(cur.to) - s0 || 30);
        this.setState({ clip: cur.taskId != null ? { taskId: cur.taskId, title: cur.title, dur: d, start: s0 } : { taskId: null, title: cur.title, kind: cur.kind, dur: d, start: s0 }, ...closeEd }); },
"""

SAVE = r"""        // Repeats: turning one on, editing a series, or switching it off from this day.
        {
          const pt = R.patternFor(edRep, edAnchor), len = e0 - s0, isTask = ed.taskId != null;
          if (pt && pt.endDate && pt.endDate < ed.date) return setEd({ err: 'The end date is before this day.' });
          if (pt && this.state.repOff && ed.mode !== 'repeat') return setEd({ err: 'Repeats aren’t set up on the server yet: run the repeat_rules migration in Supabase (see README).' });
          if (pt && isTask && !taskById(ed.taskId)) return setEd({ err: 'That task isn’t on your to-do list any more.' });
          const fields = { title, kind: isTask ? 'other' : ed.kind, dur: len, start: s0 };
          const newRule = (from, p) => ({ id: 'r' + Date.now(), taskId: isTask ? ed.taskId : null, ...fields, startDate: from, ...p, skip: [], doneDays: [] });
          const taskEdit = () => { if (isTask) pushTaskEdit(ed.taskId, title, len * 60, (ed.note || '').trim(), ed.kind && ed.kind !== 'task' ? ed.kind : null); };
          const s2 = this.state;
          if (ed.mode === 'repeat') {
            const r = edRule; if (!r) return this.setState(closeEd);
            let repeats = s2.repeats || [], patch = {};
            if (!pt) {
              // Stop repeating from this day; keep earlier days, and this day as a one-off.
              repeats = R.endFrom(repeats, r.id, ed.date);
              if (isTask) patch.dayPlan = s2.dayPlan.filter((b) => !(b.taskId === ed.taskId && b.date === ed.date)).concat([{ id: 'p' + ed.taskId + '-' + Date.now(), date: ed.date, start: s0, taskId: ed.taskId }]);
              else patch.weekItems = s2.weekItems.concat([{ id: 'w' + Date.now(), date: ed.date, start: s0, dur: len, title, kind: ed.kind }]);
            } else if ((pt.unit !== r.unit || pt.every !== r.every || pt.weekdays.join() !== r.weekdays.join()) && ed.date > r.startDate) {
              // A new pattern applies from this day; the old one ends the day before.
              repeats = R.endFrom(repeats, r.id, ed.date).concat([newRule(ed.date, R.patternFor(edRep, ed.date))]);
            } else repeats = repeats.map((x) => (x.id === r.id ? { ...x, ...fields, ...pt } : x));
            this.setState({ repeats, ...patch, ...closeEd });
            return taskEdit();
          }
          if (pt) {
            const patch = { repeats: (s2.repeats || []).concat([newRule(ed.date, pt)]), ...closeEd };
            if (ed.mode === 'item') patch.weekItems = s2.weekItems.filter((b) => b.id !== ed.id);
            if (ed.mode === 'task') patch.dayPlan = s2.dayPlan.filter((b) => b.id !== ed.id);
            this.setState(patch);
            return taskEdit();
          }
        }
"""

CLIP_VALS = r"""      clipOn: !!st.clip && st.view !== 'month',
      clipText: st.clip ? 'Copied “' + st.clip.title + '”. ' + (st.view === 'week' ? 'Tap an empty spot on any day to paste it.' : 'Tap a time to paste it here, or go to another day first.') + ' Paste as often as you like.' : '',
      clipDone: () => this.setState({ clip: null }),
      repErrOn: !!st.repErr, repErr: st.repErr || '',
"""
