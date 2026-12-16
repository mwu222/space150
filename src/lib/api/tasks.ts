// Home → To-do list. Also feeds the Schedule page's Day view.
import { sb, unwrap, myId } from "../supabase";
import type { Task } from "../types";

/** Crossed-off tasks are deleted this long after they were ticked. */
export const DONE_KEEP_MS = 24 * 60 * 60 * 1000;

export async function listTasks(): Promise<Task[]> {
  const rows = unwrap(await sb().from("tasks").select("*").order("done").order("position").order("created_at")) as Task[];
  return clearOldDone(rows);
}

/** Deletes tasks crossed off more than a day ago (unless they're on the schedule) and returns the rest.
 *  A crossed-off task with no completed_at (ticked before this existed) starts its day now. */
async function clearOldDone(rows: Task[], now = Date.now()): Promise<Task[]> {
  const split = splitDone(rows, now), unstamped = split.unstamped;
  // Tasks on the schedule (placed on a day, or repeating) are never cleared.
  const scheduled = split.expired.length ? await scheduledTaskIds() : new Set<string>();
  if (scheduled === null) return rows;   // couldn't check: keep everything this time
  const expired = split.expired.filter((t) => !scheduled.has(t.id));
  const stamp = new Date(now).toISOString();
  await Promise.all([
    ...expired.map((t) => sb().from("tasks").delete().eq("id", t.id).then(() => {}, () => {})),
    ...unstamped.map((t) => sb().from("tasks").update({ completed_at: stamp }).eq("id", t.id).then(() => {}, () => {})),
  ]);
  const gone = new Set(expired.map((t) => t.id));
  return rows.filter((t) => !gone.has(t.id)).map((t) => (unstamped.includes(t) ? { ...t, completed_at: stamp } : t));
}

/** Ids of tasks that are on the schedule: placed on a day (Day/Week) or repeating. null if it couldn't be checked. */
async function scheduledTaskIds(): Promise<Set<string> | null> {
  const placed = await sb().from("task_placements").select("task_id");
  if (placed.error) return null;
  const ids = new Set<string>((placed.data || []).map((r: { task_id: string }) => r.task_id));
  const reps = await sb().from("repeat_rules").select("task_id");   // missing table (migration not run) = no repeats
  for (const r of (reps.error ? [] : reps.data || []) as { task_id: string | null }[]) if (r.task_id) ids.add(r.task_id);
  return ids;
}

export function splitDone(rows: Task[], now = Date.now()) {
  const expired = rows.filter((t) => t.done && t.completed_at && now - new Date(t.completed_at).getTime() >= DONE_KEEP_MS);
  const unstamped = rows.filter((t) => t.done && !t.completed_at);
  return { expired, unstamped };
}

/** planMinutes: the "time allocated" chips (25m, 45m, custom…). Leave empty for no plan. */
/** showFrom: a future day (YYYY-MM-DD) — the task stays off the Home list until then. */
export async function addTask(text: string, planMinutes?: number | null, showFrom?: string | null): Promise<Task> {
  const user_id = await myId();
  return unwrap(await sb().from("tasks").insert({
    user_id, text: text.trim(), plan_sec: planMinutes ? Math.round(planMinutes * 60) : null, ...(showFrom ? { show_from: showFrom } : {}),
  }).select().single()) as Task;
}

export async function updateTask(id: string, patch: Partial<Pick<Task, "text" | "done" | "plan_sec" | "position" | "note" | "kind" | "tag_id">>): Promise<Task> {
  // Ticking a task starts its one-day countdown to being cleared; unticking stops it.
  const full = "done" in patch ? { ...patch, completed_at: patch.done ? new Date().toISOString() : null } : patch;
  return unwrap(await sb().from("tasks").update(full).eq("id", id).select().single()) as Task;
}

export const toggleTask = (id: string, done: boolean) => updateTask(id, { done });

export async function deleteTask(id: string) {
  unwrap(await sb().from("tasks").delete().eq("id", id));
}

/** Drag-to-reorder: pass ids in their new order. */
export async function reorderTasks(ids: string[]) {
  await Promise.all(ids.map((id, position) => sb().from("tasks").update({ position }).eq("id", id)));
}

/** Live updates, so editing on Home shows up on Schedule (and on other devices) straight away. */
export function onTasksChange(cb: () => void) {
  const ch = sb().channel("tasks-" + Math.random().toString(36).slice(2))
    .on("postgres_changes", { event: "*", schema: "public", table: "tasks" }, cb)
    .subscribe();
  return () => { sb().removeChannel(ch); };
}
