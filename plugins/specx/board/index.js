"use strict";
var SpecxBoard;
(function (SpecxBoard) {
    SpecxBoard.STATUSES = ["draft", "todo", "in-progress", "blocked", "in-review", "done", "cancelled"];
    SpecxBoard.LANES = ["draft", "todo", "in-progress", "blocked", "in-review", "done"];
    SpecxBoard.PRIORITIES = ["urgent", "high", "medium", "low"];
})(SpecxBoard || (SpecxBoard = {}));
/// <reference path="types.ts" />
var SpecxBoard;
(function (SpecxBoard) {
    SpecxBoard.STATUS_LABEL = {
        draft: "Draft",
        todo: "To do",
        "in-progress": "In progress",
        blocked: "Blocked",
        "in-review": "In review",
        done: "Done",
        cancelled: "Cancelled",
    };
    SpecxBoard.STATUS_VAR = {
        draft: "--draft",
        todo: "--todo",
        "in-progress": "--run",
        blocked: "--blocked",
        "in-review": "--review",
        done: "--done",
        cancelled: "--cancelled",
    };
    SpecxBoard.PRIORITY_LABEL = {
        urgent: "Urgent",
        high: "High",
        medium: "Medium",
        low: "Low",
    };
    /** The priority of a task. A task without a priority is medium (BOARD-R3). */
    function priorityOf(task) {
        return task.priority ?? "medium";
    }
    SpecxBoard.priorityOf = priorityOf;
    /** Ranked tasks in rank order. Unranked tasks come last, in file order (BOARD-R5, BOARD-R8). */
    function rankOrder(tasks) {
        return tasks
            .map((task, index) => ({ task, index }))
            .sort((a, b) => {
            const ra = a.task.rank;
            const rb = b.task.rank;
            if (ra == null || rb == null) {
                if (ra == null && rb == null)
                    return a.index - b.index;
                return ra == null ? 1 : -1;
            }
            return ra - rb || a.index - b.index;
        })
            .map((entry) => entry.task);
    }
    SpecxBoard.rankOrder = rankOrder;
    /** Tasks with the given status and priority, in board order. */
    function bandOf(tasks, status, priority) {
        const members = tasks.filter((t) => t.status === status && priorityOf(t) === priority);
        return status === "done" ? newestFirst(members) : rankOrder(members);
    }
    SpecxBoard.bandOf = bandOf;
    /** The done lane lists the newest update first (BOARD-R9). */
    function newestFirst(tasks) {
        return tasks
            .map((task, index) => ({ task, index }))
            .sort((a, b) => (b.task.updated ?? "").localeCompare(a.task.updated ?? "") || a.index - b.index)
            .map((entry) => entry.task);
    }
    SpecxBoard.newestFirst = newestFirst;
    /** A PR value is a link only when it starts with https:// or http:// (BOARD-R31). */
    function safeLink(value) {
        return typeof value === "string" && /^https?:\/\//.test(value) ? value : null;
    }
    SpecxBoard.safeLink = safeLink;
    function el(tag, className, text) {
        const node = document.createElement(tag);
        if (className)
            node.className = className;
        if (text !== undefined && text !== null)
            node.textContent = String(text);
        return node;
    }
    SpecxBoard.el = el;
    function cardNode(task) {
        const classes = ["card"];
        if (task.status === "blocked")
            classes.push("blocked");
        const node = el("article", classes.join(" "));
        node.dataset.id = task.id;
        node.setAttribute("aria-label", task.id);
        node.appendChild(el("div", "id", task.id + (task.milestone ? `  ·  ${task.milestone}` : "")));
        node.appendChild(el("div", "title", task.title || "(no title)"));
        if (task.agent)
            node.appendChild(el("div", "meta", `Agent ${task.agent}`));
        if (task.branch)
            node.appendChild(el("div", "meta branch", task.branch));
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
        }
        else if (task.pr) {
            node.appendChild(el("div", "meta", `PR ${task.pr}`));
        }
        const log = task.log ?? [];
        if (log.length) {
            const last = log[log.length - 1];
            node.appendChild(el("div", "meta", `${last.time}  ${last.text}`));
        }
        return node;
    }
    SpecxBoard.cardNode = cardNode;
    /** Draw the lanes, bands, and cards. The page is a view only. */
    function renderBoard(container, data) {
        const tasks = data.tasks ?? [];
        container.textContent = "";
        for (const status of SpecxBoard.LANES) {
            const lane = el("section", "lane");
            lane.dataset.status = status;
            lane.setAttribute("aria-label", SpecxBoard.STATUS_LABEL[status]);
            lane.style.setProperty("--c", `var(${SpecxBoard.STATUS_VAR[status]})`);
            const head = el("div", "lane-head");
            head.appendChild(el("h2", null, SpecxBoard.STATUS_LABEL[status]));
            head.appendChild(el("span", "count", tasks.filter((t) => t.status === status).length));
            lane.appendChild(head);
            for (const priority of SpecxBoard.PRIORITIES) {
                const band = el("div", "band");
                band.dataset.status = status;
                band.dataset.priority = priority;
                band.appendChild(el("div", "band-label", SpecxBoard.PRIORITY_LABEL[priority]));
                for (const task of bandOf(tasks, status, priority))
                    band.appendChild(cardNode(task));
                lane.appendChild(band);
            }
            if (!tasks.some((t) => t.status === status))
                lane.appendChild(el("div", "empty", "Nothing here."));
            container.appendChild(lane);
        }
        const cancelled = tasks.filter((t) => t.status === "cancelled");
        const lane = el("details", "lane cancelled-lane");
        lane.dataset.status = "cancelled";
        lane.appendChild(el("summary", null, `Cancelled (${cancelled.length})`));
        for (const task of cancelled)
            lane.appendChild(cardNode(task));
        container.appendChild(lane);
    }
    SpecxBoard.renderBoard = renderBoard;
    /** Draw the build bar, its legend, and the list of tasks in progress. */
    function renderSummary(bar, legend, working, tasks) {
        bar.textContent = "";
        legend.textContent = "";
        working.textContent = "";
        for (const status of SpecxBoard.STATUSES) {
            const count = tasks.filter((t) => t.status === status).length;
            if (count > 0) {
                const segment = el("span");
                segment.style.flexGrow = String(count);
                segment.style.background = `var(${SpecxBoard.STATUS_VAR[status]})`;
                segment.title = `${SpecxBoard.STATUS_LABEL[status]}: ${count}`;
                bar.appendChild(segment);
            }
            const item = el("li");
            item.style.setProperty("--c", `var(${SpecxBoard.STATUS_VAR[status]})`);
            item.appendChild(el("strong", null, count));
            item.appendChild(document.createTextNode(` ${SpecxBoard.STATUS_LABEL[status].toLowerCase()}`));
            legend.appendChild(item);
        }
        const busy = tasks.filter((t) => t.status === "in-progress");
        if (!busy.length)
            working.appendChild(el("li", null, "Nothing is in progress."));
        for (const task of busy) {
            working.appendChild(el("li", null, `${task.agent || "unassigned"}  →  ${task.id}  ${task.title || ""}`));
        }
    }
    SpecxBoard.renderSummary = renderSummary;
})(SpecxBoard || (SpecxBoard = {}));
/// <reference path="types.ts" />
/// <reference path="render.ts" />
var SpecxBoard;
(function (SpecxBoard) {
    /** The task data is inside the page, in the script element with id specx-data. */
    function readData() {
        const element = document.getElementById("specx-data");
        const parsed = element ? JSON.parse(element.textContent ?? "{}") : { tasks: [] };
        return { generatedAt: parsed.generatedAt, tasks: parsed.tasks ?? [] };
    }
    SpecxBoard.readData = readData;
    function start() {
        const data = readData();
        SpecxBoard.renderBoard(document.getElementById("lanes"), data);
        SpecxBoard.renderSummary(document.getElementById("bar"), document.getElementById("legend"), document.getElementById("working"), data.tasks);
        document.getElementById("updated").textContent = `Updated ${data.generatedAt ?? "unknown"}`;
    }
    SpecxBoard.start = start;
})(SpecxBoard || (SpecxBoard = {}));
if (typeof document !== "undefined") {
    SpecxBoard.start();
}
