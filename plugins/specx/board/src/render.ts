/// <reference path="types.ts" />
namespace SpecxBoard {
  export const STATUS_LABEL: Record<Status, string> = {
    draft: "Draft",
    todo: "To do",
    "in-progress": "In progress",
    blocked: "Blocked",
    "in-review": "In review",
    done: "Done",
    cancelled: "Cancelled",
  };
  export const STATUS_VAR: Record<Status, string> = {
    draft: "--draft",
    todo: "--todo",
    "in-progress": "--run",
    blocked: "--blocked",
    "in-review": "--review",
    done: "--done",
    cancelled: "--cancelled",
  };
  export const PRIORITY_LABEL: Record<Priority, string> = {
    urgent: "Urgent",
    high: "High",
    medium: "Medium",
    low: "Low",
  };

  /** The priority of a task. A task without a priority is medium (BOARD-R3). */
  export function priorityOf(task: Task): Priority {
    return task.priority ?? "medium";
  }

  /** Ranked tasks in rank order. Unranked tasks come last, in file order (BOARD-R5, BOARD-R8). */
  export function rankOrder(tasks: Task[]): Task[] {
    return tasks
      .map((task, index) => ({ task, index }))
      .sort((a, b) => {
        const ra = a.task.rank;
        const rb = b.task.rank;
        if (ra == null || rb == null) {
          if (ra == null && rb == null) return a.index - b.index;
          return ra == null ? 1 : -1;
        }
        return ra - rb || a.index - b.index;
      })
      .map((entry) => entry.task);
  }

  /** Tasks with the given status and priority, in board order. */
  export function bandOf(tasks: Task[], status: Status, priority: Priority): Task[] {
    const members = tasks.filter((t) => t.status === status && priorityOf(t) === priority);
    return status === "done" ? newestFirst(members) : rankOrder(members);
  }

  /** The done lane lists the newest update first (BOARD-R9). */
  export function newestFirst(tasks: Task[]): Task[] {
    return tasks
      .map((task, index) => ({ task, index }))
      .sort((a, b) => (b.task.updated ?? "").localeCompare(a.task.updated ?? "") || a.index - b.index)
      .map((entry) => entry.task);
  }

  /** A PR value is a link only when it starts with https:// or http:// (BOARD-R31). */
  export function safeLink(value: string | null | undefined): string | null {
    return typeof value === "string" && /^https?:\/\//.test(value) ? value : null;
  }

  export function el<K extends keyof HTMLElementTagNameMap>(
    tag: K,
    className?: string | null,
    text?: string | number | null,
  ): HTMLElementTagNameMap[K] {
    const node = document.createElement(tag);
    if (className) node.className = className;
    if (text !== undefined && text !== null) node.textContent = String(text);
    return node;
  }

  export function cardNode(task: Task, readOnly: boolean): HTMLElement {
    const classes = ["card"];
    if (task.status === "blocked") classes.push("blocked");
    if (readOnly) classes.push("readonly");
    const node = el("article", classes.join(" "));
    node.dataset.id = task.id;
    node.setAttribute("aria-label", task.id);
    if (!readOnly) node.tabIndex = 0;
    node.appendChild(el("div", "id", task.id + (task.milestone ? `  ·  ${task.milestone}` : "")));
    node.appendChild(el("div", "title", task.title || "(no title)"));
    if (task.agent) node.appendChild(el("div", "meta", `Agent ${task.agent}`));
    if (task.branch) node.appendChild(el("div", "meta branch", task.branch));
    if (task.depends_on && task.depends_on.length) {
      node.appendChild(el("div", "meta", `Waits for ${task.depends_on.join(", ")}`));
    }
    const url = safeLink(task.pr);
    if (url) {
      const line = el("div", "meta");
      const link = el("a", null, "Pull request");
      link.href = url;
      link.target = "_blank";
      link.rel = "noopener noreferrer";
      line.appendChild(link);
      node.appendChild(line);
    } else if (task.pr) {
      node.appendChild(el("div", "meta", `PR ${task.pr}`));
    }
    const log = task.log ?? [];
    if (log.length) {
      const last = log[log.length - 1];
      node.appendChild(el("div", "meta", `${last.time}  ${last.text}`));
    }
    return node;
  }

  /** Draw the lanes, bands, and cards. Cards are read-only when readOnly is true. */
  export function renderBoard(container: HTMLElement, data: BoardData, readOnly: boolean): void {
    const tasks = data.tasks ?? [];
    container.textContent = "";
    for (const status of LANES) {
      const lane = el("section", "lane");
      lane.dataset.status = status;
      lane.setAttribute("aria-label", STATUS_LABEL[status]);
      lane.style.setProperty("--c", `var(${STATUS_VAR[status]})`);
      const head = el("div", "lane-head");
      head.appendChild(el("h2", null, STATUS_LABEL[status]));
      head.appendChild(el("span", "count", tasks.filter((t) => t.status === status).length));
      lane.appendChild(head);
      for (const priority of PRIORITIES) {
        const band = el("div", "band");
        band.dataset.status = status;
        band.dataset.priority = priority;
        band.appendChild(el("div", "band-label", PRIORITY_LABEL[priority]));
        for (const task of bandOf(tasks, status, priority)) band.appendChild(cardNode(task, readOnly));
        lane.appendChild(band);
      }
      if (!tasks.some((t) => t.status === status)) lane.appendChild(el("div", "empty", "Nothing here."));
      container.appendChild(lane);
    }
    const cancelled = tasks.filter((t) => t.status === "cancelled");
    const lane = el("details", "lane cancelled-lane");
    lane.dataset.status = "cancelled";
    lane.appendChild(el("summary", null, `Cancelled (${cancelled.length})`));
    for (const task of cancelled) lane.appendChild(cardNode(task, readOnly));
    container.appendChild(lane);
  }

  /** Draw the build bar, its legend, and the list of tasks in progress. */
  export function renderSummary(bar: HTMLElement, legend: HTMLElement, working: HTMLElement, tasks: Task[]): void {
    bar.textContent = "";
    legend.textContent = "";
    working.textContent = "";
    for (const status of STATUSES) {
      const count = tasks.filter((t) => t.status === status).length;
      if (count > 0) {
        const segment = el("span");
        segment.style.flexGrow = String(count);
        segment.style.background = `var(${STATUS_VAR[status]})`;
        segment.title = `${STATUS_LABEL[status]}: ${count}`;
        bar.appendChild(segment);
      }
      const item = el("li");
      item.style.setProperty("--c", `var(${STATUS_VAR[status]})`);
      item.appendChild(el("strong", null, count));
      item.appendChild(document.createTextNode(` ${STATUS_LABEL[status].toLowerCase()}`));
      legend.appendChild(item);
    }
    const busy = tasks.filter((t) => t.status === "in-progress");
    if (!busy.length) working.appendChild(el("li", null, "Nothing is in progress."));
    for (const task of busy) {
      working.appendChild(el("li", null, `${task.agent || "unassigned"}  →  ${task.id}  ${task.title || ""}`));
    }
  }
}
