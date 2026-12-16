import { describe as group, expect, it } from "vitest";
import { describe, draftOf, endFrom, fromRow, isDoneOn, occursOn, patternFor, presetOf, ruleForDay, skipDay, toggleDone, type Rule } from "../lib/repeat";

const rule = (p: Partial<Rule>): Rule => ({ id: "r", taskId: null, title: "Gym", kind: "other", dur: 60, startDate: "2026-11-02", start: 540,
  unit: "day", every: 1, weekdays: [], endDate: null, skip: [], doneDays: [], ...p });
const days = (r: Rule, from: string, n: number) => { const out: string[] = []; const d = new Date(from + "T12:00:00");
  for (let i = 0; i < n; i++) { const s = d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); if (occursOn(r, s)) out.push(s); d.setDate(d.getDate() + 1); } return out; };

group("repeat rules", () => {
  it("daily, every 3 days, skipped days and an end date", () => {
    expect(days(rule({}), "2026-11-01", 5)).toEqual(["2026-11-02", "2026-11-03", "2026-11-04", "2026-11-05"]);
    expect(days(rule({ every: 3 }), "2026-11-01", 12)).toEqual(["2026-11-02", "2026-11-05", "2026-11-08", "2026-11-11"]);
    expect(days(rule({ skip: ["2026-11-03"], endDate: "2026-11-04" }), "2026-11-01", 30)).toEqual(["2026-11-02", "2026-11-04"]);
  });
  it("weekly on chosen days, every 2 weeks (2026-11-02 is a Monday)", () => {
    expect(days(rule({ unit: "week", weekdays: [1, 3] }), "2026-11-01", 14)).toEqual(["2026-11-02", "2026-11-04", "2026-11-09", "2026-11-11"]);
    expect(days(rule({ unit: "week", every: 2, weekdays: [1] }), "2026-11-01", 30)).toEqual(["2026-11-02", "2026-11-16", "2026-11-30"]);
  });
  it("monthly keeps the date and uses the last day of shorter months", () => {
    expect(days(rule({ unit: "month", startDate: "2026-01-31" }), "2026-01-01", 120)).toEqual(["2026-01-31", "2026-02-28", "2026-03-31", "2026-04-30"]);
  });
  it("presets, drafts and descriptions", () => {
    expect(patternFor({ preset: "weekly", every: 1, unit: "week", weekdays: [], endDate: "" }, "2026-11-04")).toEqual({ unit: "week", every: 1, weekdays: [3], endDate: null });
    expect(patternFor({ preset: "custom", every: "2", unit: "week", weekdays: [3, 1], endDate: "2027-01-01" }, "2026-11-04")).toEqual({ unit: "week", every: 2, weekdays: [1, 3], endDate: "2027-01-01" });
    expect(patternFor(draftOf(null), "2026-11-04")).toBeNull();
    expect(presetOf(rule({ unit: "week", weekdays: [1] }))).toBe("weekly");
    expect(presetOf(rule({ unit: "week", weekdays: [1, 3] }))).toBe("custom");
    expect(describe(rule({ unit: "week", every: 2, weekdays: [1, 3], endDate: "2027-03-01" }))).toBe("Every 2 weeks on Mon, Wed until Mar 1");
    expect(describe(rule({ unit: "month", startDate: "2026-11-22" }))).toBe("Every month on the 22nd");
  });
});

group("repeating to-do tasks", () => {
  const a = rule({ id: "a", taskId: "t", startDate: "2026-11-01", endDate: "2026-11-09", doneDays: ["2026-11-03"] });
  const b = rule({ id: "b", taskId: "t", startDate: "2026-11-10" });
  it("are done per day; other tasks use their own flag", () => {
    expect(isDoneOn({ id: "t", done: true }, "2026-11-04", [a, b])).toBe(false);
    expect(isDoneOn({ id: "t", done: false }, "2026-11-03", [a, b])).toBe(true);
    expect(isDoneOn({ id: "x", done: true }, "2026-11-04", [a, b])).toBe(true);
    expect(ruleForDay([a, b], "t", "2026-12-01")?.id).toBe("b");
  });
  it("tick and untick one day only", () => {
    const on = toggleDone([a, b], "t", "2026-11-12");
    expect(on.find((r) => r.id === "b")!.doneDays).toEqual(["2026-11-12"]);
    const off = toggleDone(on, "t", "2026-11-03");
    expect(off.find((r) => r.id === "a")!.doneDays).toEqual([]);
    expect(off.find((r) => r.id === "b")!.doneDays).toEqual(["2026-11-12"]);
  });
  it("remove this day, this & future days, or the whole series", () => {
    expect(skipDay([b], "b", "2026-11-12")[0].skip).toEqual(["2026-11-12"]);
    expect(endFrom([b], "b", "2026-11-20")[0].endDate).toBe("2026-11-19");
    expect(endFrom([b], "b", "2026-11-10")).toEqual([]);
  });
  it("reads database rows", () => {
    const r = fromRow({ id: "1", task_id: "t", title: "", kind: "other", tag_id: "g", duration_min: 30, start_day: "2026-11-01", start_min: 600, unit: "week", every: 1, weekdays: [0], end_day: null, skip_days: null, done_days: ["2026-11-01"] }, (x) => "t:" + x.tag_id);
    expect(r).toMatchObject({ taskId: "t", kind: "t:g", startDate: "2026-11-01", skip: [], doneDays: ["2026-11-01"] });
  });
});

group("crossed-off tasks", () => {
  it("are cleared a day after they were ticked", async () => {
    const { splitDone } = await import("../lib/api/tasks");
    const now = Date.parse("2026-12-16T12:00:00Z"), t = (id: string, done: boolean, at: string | null) => ({ id, done, completed_at: at } as any);
    const rows = [t("a", true, "2026-12-15T11:00:00Z"), t("b", true, "2026-12-15T13:00:00Z"), t("c", false, null), t("d", true, null)];
    const { expired, unstamped } = splitDone(rows, now);
    expect(expired.map((x) => x.id)).toEqual(["a"]);
    expect(unstamped.map((x) => x.id)).toEqual(["d"]);
  });
});
