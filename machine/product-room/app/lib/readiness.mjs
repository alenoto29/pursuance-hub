import { SEATS } from "./seats.mjs";

const statuses = new Set(["READY", "NEEDS_CONTEXT", "REVISE"]);
const owners = new Set(SEATS.map(s => s.key));
const object = x => x !== null && typeof x === "object" && !Array.isArray(x);
const text = x => typeof x === "string" && x.trim().length > 0;
const strings = x => Array.isArray(x) && x.every(text);

/** Structural checks only; the chair/roles must verify the cited evidence itself. */
export function validateHandoff(h) {
  const errors = [];
  if (!object(h)) return ["handoff.json must be an object"];
  if (h.schema_version !== 1) errors.push("schema_version must be 1");
  if (h.purpose !== "implementation-handoff") errors.push("purpose must be implementation-handoff");
  if (!statuses.has(h.status)) errors.push("Unknown readiness status");
  if (!object(h.scope) || !strings(h.scope.in) || !h.scope.in.length || !strings(h.scope.out)) errors.push("scope requires a nonempty in array and an out array");
  for (const field of ["evidence_refs", "assumptions", "blockers", "decisions"]) {
    if (!strings(h[field])) errors.push(`${field} must be an array of nonempty strings`);
  }
  if (!object(h.authorization) || !text(h.authorization.source) || !text(h.authorization.scope)
      || !/^(planning_only|implementation_authorized|unclear)(:|\s|$)/.test(h.authorization.scope)) {
    errors.push("authorization requires its real source and explicit scope");
  }
  if (!Array.isArray(h.tasks)) return [...errors, "tasks must be an array"];
  const tasks = new Map();
  for (const task of h.tasks) {
    if (!object(task) || !text(task.id)) { errors.push("Each task requires an id"); continue; }
    if (tasks.has(task.id)) errors.push(`Duplicate task ${task.id}`);
    tasks.set(task.id, task);
    if (!owners.has(task.owner)) errors.push(`Task ${task.id} requires a department owner`);
    if (!strings(task.depends_on)) errors.push(`Task ${task.id} requires depends_on array`);
    if (!strings(task.acceptance) || !task.acceptance.length) errors.push(`Task ${task.id} requires acceptance criteria`);
  }
  const visiting = new Set(), visited = new Set();
  function visit(id) {
    if (visiting.has(id)) { errors.push(`Task dependency cycle at ${id}`); return; }
    if (visited.has(id)) return;
    const task = tasks.get(id);
    visiting.add(id);
    for (const dep of Array.isArray(task.depends_on) ? task.depends_on : []) {
      if (!tasks.has(dep)) errors.push(`Task ${id} has missing dependency ${dep}`);
      else visit(dep);
    }
    visiting.delete(id); visited.add(id);
  }
  for (const id of tasks.keys()) visit(id);
  if (h.first_task_id !== null && (!text(h.first_task_id) || !tasks.has(h.first_task_id))) errors.push("first_task_id must reference an existing task or be null");
  if (h.status === "READY") {
    if (!Array.isArray(h.blockers) || h.blockers.length) errors.push("READY cannot have unresolved blockers");
    if (!Array.isArray(h.evidence_refs) || !h.evidence_refs.length) errors.push("READY requires evidence references");
    const first = tasks.get(h.first_task_id);
    if (!first) errors.push("READY requires a first task");
    else if (!Array.isArray(first.depends_on) || first.depends_on.length) errors.push("First task must have no pending dependencies");
  }
  return [...new Set(errors)];
}
