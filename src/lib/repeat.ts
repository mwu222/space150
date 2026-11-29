// Repeating schedule entries, in the Schedule board's shape:
// { id, taskId|null, title, kind, dur, startDate, start, unit: 'day'|'week'|'month', every, weekdays: number[], endDate|null, skip: string[], doneDays: string[] }
// taskId set → a to-do task repeats (ticked done per day); otherwise an item (title/kind/dur).
export type Unit = "day" | "week" | "month";
export interface Rule {
  id: string; taskId: string | null; title: string; kind: string; dur: number; startDate: string; start: number;
  unit: Unit; every: number; weekdays: number[]; endDate: string | null; skip: string[]; doneDays: string[];
}
export type Preset = "none" | "daily" | "weekly" | "monthly" | "custom";
export interface RepDraft { preset: Preset; every: number | string; unit: Unit; weekdays: number[]; endDate: string }

const DOW = ["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"];
const MON = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"];
const parse = (s: string) => { const [y, m, d] = s.split("-").map(Number); return new Date(y, m - 1, d); };
const iso = (d: Date) => d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0");
export const addDays = (s: string, n: number) => { const d = parse(s); d.setDate(d.getDate() + n); return iso(d); };
const utc = (s: string) => { const [y, m, d] = s.split("-").map(Number); return Date.UTC(y, m - 1, d); };
const between = (a: string, b: string) => Math.round((utc(b) - utc(a)) / 86400000);
const dow = (s: string) => parse(s).getDay();

/** Does the rule land on this day? */
export function occursOn(r: Pick<Rule, "startDate" | "endDate" | "skip" | "unit" | "every" | "weekdays">, ds: string): boolean {
  if (ds < r.startDate || (r.endDate && ds > r.endDate) || (r.skip || []).includes(ds)) return false;
  const every = Math.max(1, Number(r.every) || 1);
  if (r.unit === "day") return between(r.startDate, ds) % every === 0;
  if (r.unit === "week") {
    const wd = r.weekdays && r.weekdays.length ? r.weekdays : [dow(r.startDate)];
    if (!wd.includes(dow(ds))) return false;
    return (between(addDays(r.startDate, -dow(r.startDate)), addDays(ds, -dow(ds))) / 7) % every === 0;
  }
  const s = parse(r.startDate), d = parse(ds);
  const months = (d.getFullYear() - s.getFullYear()) * 12 + d.getMonth() - s.getMonth();
  if (months % every !== 0) return false;
  const last = new Date(d.getFullYear(), d.getMonth() + 1, 0).getDate();   // the 31st repeats on the last day of shorter months
  return d.getDate() === Math.min(s.getDate(), last);
}

/** The editor's choice → the rule's pattern (null = doesn't repeat). `day` anchors weekly and monthly repeats. */
export function patternFor(d: RepDraft, day: string): Pick<Rule, "unit" | "every" | "weekdays" | "endDate"> | null {
  const endDate = d.endDate || null;
  if (d.preset === "none") return null;
  if (d.preset === "daily") return { unit: "day", every: 1, weekdays: [], endDate };
  if (d.preset === "weekly") return { unit: "week", every: 1, weekdays: [dow(day)], endDate };
  if (d.preset === "monthly") return { unit: "month", every: 1, weekdays: [], endDate };
  const every = Math.max(1, Math.min(99, Math.round(Number(d.every)) || 1));
  return { unit: d.unit, every, weekdays: d.unit === "week" ? (d.weekdays.length ? [...d.weekdays].sort() : [dow(day)]) : [], endDate };
}

export function presetOf(r: Pick<Rule, "unit" | "every" | "weekdays" | "startDate">): Preset {
  if (r.every !== 1) return "custom";
  if (r.unit === "day") return "daily";
  if (r.unit === "month") return "monthly";
  return r.weekdays.length === 1 && r.weekdays[0] === dow(r.startDate) ? "weekly" : "custom";
}
export const draftOf = (r: Rule | null): RepDraft => r
  ? { preset: presetOf(r), every: r.every, unit: r.unit, weekdays: r.weekdays, endDate: r.endDate || "" }
  : { preset: "none", every: 1, unit: "week", weekdays: [], endDate: "" };

const ord = (n: number) => n + (n % 10 === 1 && n !== 11 ? "st" : n % 10 === 2 && n !== 12 ? "nd" : n % 10 === 3 && n !== 13 ? "rd" : "th");
/** "Every day", "Every 2 weeks on Mon, Wed", "Every month on the 15th until Mar 1" */
export function describe(r: Pick<Rule, "unit" | "every" | "weekdays" | "startDate" | "endDate">): string {
  const n = Math.max(1, Number(r.every) || 1);
  let s = "Every " + (n === 1 ? r.unit : n + " " + r.unit + "s");
  if (r.unit === "week") s += " on " + (r.weekdays.length ? r.weekdays : [dow(r.startDate)]).map((d) => DOW[d]).join(", ");
  if (r.unit === "month") s += " on the " + ord(parse(r.startDate).getDate());
  if (r.endDate) { const e = parse(r.endDate); s += " until " + MON[e.getMonth()] + " " + e.getDate(); }
  return s;
}

/** A to-do task with a repeat is done per day; any other task uses its own done flag. */
export function isDoneOn(t: { id: string | number; done: boolean }, ds: string, rules: Rule[]): boolean {
  const rs = rules.filter((r) => r.taskId === t.id);
  return rs.length ? rs.some((r) => (r.doneDays || []).includes(ds)) : !!t.done;
}
/** The series of this task that covers `ds` (or its latest one): it records that day's tick. */
export function ruleForDay(rules: Rule[], taskId: string | number, ds: string): Rule | null {
  const rs = rules.filter((r) => r.taskId === taskId).sort((a, b) => (a.startDate < b.startDate ? 1 : -1));
  return rs.find((r) => r.startDate <= ds && (!r.endDate || ds <= r.endDate)) || rs[0] || null;
}
/** Tick or untick one day of a repeating task. Returns the new rules list. */
export function toggleDone(rules: Rule[], taskId: string | number, ds: string): Rule[] {
  const done = rules.some((r) => r.taskId === taskId && (r.doneDays || []).includes(ds));
  if (done) return rules.map((r) => (r.taskId === taskId && (r.doneDays || []).includes(ds) ? { ...r, doneDays: r.doneDays.filter((x) => x !== ds) } : r));
  const own = ruleForDay(rules, taskId, ds);
  return rules.map((r) => (own && r.id === own.id ? { ...r, doneDays: [...(r.doneDays || []), ds].sort() } : r));
}
/** Stop a series from `ds` on: earlier days stay. Returns the new rules list. */
export function endFrom(rules: Rule[], id: string, ds: string): Rule[] {
  const r = rules.find((x) => x.id === id);
  if (!r) return rules;
  return ds <= r.startDate ? rules.filter((x) => x.id !== id) : rules.map((x) => (x.id === id ? { ...x, endDate: addDays(ds, -1) } : x));
}
export const skipDay = (rules: Rule[], id: string, ds: string): Rule[] =>
  rules.map((r) => (r.id === id ? { ...r, skip: [...new Set([...(r.skip || []), ds])] } : r));

/** Database row (repeat_rules) → board rule. `kindOf` turns kind/tag_id into the board's kind id. */
export function fromRow(r: any, kindOf: (row: any) => string = (row) => row.kind): Rule {
  return { id: r.id, taskId: r.task_id ?? null, title: r.title || "", kind: kindOf(r), dur: r.duration_min, startDate: r.start_day, start: r.start_min,
    unit: r.unit, every: r.every || 1, weekdays: r.weekdays || [], endDate: r.end_day || null, skip: r.skip_days || [], doneDays: r.done_days || [] };
}
/** Board rule → database columns (without kind/tag_id, which need the tag lookup). */
export const toRow = (x: Rule) => ({
  task_id: x.taskId ?? null, title: x.title, duration_min: x.dur, start_day: x.startDate, start_min: x.start, unit: x.unit, every: x.every,
  weekdays: x.weekdays || [], end_day: x.endDate || null, skip_days: x.skip || [], done_days: x.doneDays || [],
});
