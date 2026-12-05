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
    function cardNode(task, readOnly) {
        const classes = ["card"];
        if (task.status === "blocked")
            classes.push("blocked");
        if (readOnly)
            classes.push("readonly");
        const node = el("article", classes.join(" "));
        node.dataset.id = task.id;
        node.setAttribute("aria-label", task.id);
        if (!readOnly)
            node.tabIndex = 0;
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
    /** Draw the lanes, bands, and cards. Cards are read-only when readOnly is true. */
    function renderBoard(container, data, readOnly) {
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
                    band.appendChild(cardNode(task, readOnly));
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
            lane.appendChild(cardNode(task, readOnly));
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
    SpecxBoard.REFUSED_DONE = "Done and cancelled tasks do not move.";
    SpecxBoard.REFUSED_STATUS = "Status changes use the command line.";
    const DRAG_START_PX = 4;
    /** Shared state. The page does not redraw while a drag or a focused card is active. */
    SpecxBoard.state = { dragging: false, focusedId: null };
    /** The refusal message for a drop into a status, or null when the page may send the move. */
    function refusalFor(task, targetStatus) {
        if (task.status === "done" || task.status === "cancelled")
            return SpecxBoard.REFUSED_DONE;
        if (targetStatus === task.status)
            return null;
        if (task.status === "draft" && targetStatus === "todo")
            return null; // the server checks the spec (BOARD-R12)
        return SpecxBoard.REFUSED_STATUS;
    }
    SpecxBoard.refusalFor = refusalFor;
    /** The move for a drop. A draft card dropped in To do is a queue move (BOARD-R12). */
    function moveFor(task, target) {
        if (task.status === "draft" && target.status === "todo")
            return { kind: "queue", id: task.id };
        return { kind: "band", id: task.id, priority: target.priority, rank: target.index + 1 };
    }
    SpecxBoard.moveFor = moveFor;
    /** The index of a drop: the number of other cards whose centre is above the pointer. */
    function dropIndex(centres, pointerY) {
        return centres.filter((centre) => pointerY > centre).length;
    }
    SpecxBoard.dropIndex = dropIndex;
    /** The move for an Alt+arrow key, or null when the card cannot move that way (BOARD-R17, BOARD-R18). */
    function keyMove(task, tasks, key) {
        const priority = SpecxBoard.priorityOf(task);
        if (key === "ArrowUp" || key === "ArrowDown") {
            const members = SpecxBoard.bandOf(tasks, task.status, priority);
            const at = members.indexOf(task);
            const to = key === "ArrowUp" ? at - 1 : at + 1;
            if (at < 0 || to < 0 || to >= members.length)
                return null;
            return { kind: "band", id: task.id, priority, rank: to + 1 };
        }
        if (key === "ArrowLeft" || key === "ArrowRight") {
            const from = SpecxBoard.PRIORITIES.indexOf(priority);
            const next = key === "ArrowLeft" ? from - 1 : from + 1;
            if (next < 0 || next >= SpecxBoard.PRIORITIES.length)
                return null;
            const at = SpecxBoard.bandOf(tasks, task.status, priority).indexOf(task);
            const size = SpecxBoard.bandOf(tasks, task.status, SpecxBoard.PRIORITIES[next]).filter((t) => t !== task).length;
            return { kind: "band", id: task.id, priority: SpecxBoard.PRIORITIES[next], rank: Math.min(at + 1, size + 1) };
        }
        return null;
    }
    SpecxBoard.keyMove = keyMove;
    function cardById(container, id) {
        return container.querySelector(`.card[data-id="${CSS.escape(id)}"]`);
    }
    /** Wire pointer drag, keyboard moves, and focus memory to the lanes. */
    function attach(container, getTasks, onMove, onRefuse) {
        let drag = null;
        function taskOf(card) {
            return getTasks().find((t) => t.id === card.dataset.id);
        }
        function bandAt(x, y) {
            const under = document.elementFromPoint(x, y);
            return under?.closest(".band") ?? null;
        }
        container.addEventListener("pointerdown", (event) => {
            const card = event.target.closest(".card:not(.readonly)");
            const task = card ? taskOf(card) : undefined;
            if (!card || !task || event.button !== 0)
                return;
            drag = { card, task, startX: event.clientX, startY: event.clientY, moved: false, ghost: null };
        });
        container.addEventListener("pointermove", (event) => {
            if (!drag)
                return;
            if (!drag.moved) {
                if (Math.hypot(event.clientX - drag.startX, event.clientY - drag.startY) < DRAG_START_PX)
                    return;
                drag.moved = true;
                SpecxBoard.state.dragging = true;
                drag.card.classList.add("dragging");
                const ghost = drag.card.cloneNode(true);
                ghost.classList.add("ghost");
                document.body.appendChild(ghost);
                drag.ghost = ghost;
            }
            if (drag.ghost) {
                drag.ghost.style.left = `${event.clientX + 8}px`;
                drag.ghost.style.top = `${event.clientY + 8}px`;
            }
            document.querySelectorAll(".band.drop-target").forEach((b) => b.classList.remove("drop-target"));
            bandAt(event.clientX, event.clientY)?.classList.add("drop-target");
        });
        function finish(event, cancelled) {
            if (!drag)
                return;
            const current = drag;
            drag = null;
            current.card.classList.remove("dragging");
            current.ghost?.remove();
            document.querySelectorAll(".band.drop-target").forEach((b) => b.classList.remove("drop-target"));
            SpecxBoard.state.dragging = false;
            if (cancelled || !current.moved)
                return;
            const band = cancelled ? null : bandAt(event.clientX, event.clientY);
            if (!band || !band.dataset.status || !band.dataset.priority)
                return;
            const status = band.dataset.status;
            const message = refusalFor(current.task, status);
            if (message)
                return onRefuse(message);
            const others = Array.from(band.querySelectorAll(".card")).filter((c) => c !== current.card);
            const centres = others.map((c) => {
                const box = c.getBoundingClientRect();
                return box.top + box.height / 2;
            });
            const index = dropIndex(centres, event.clientY);
            onMove(moveFor(current.task, { status, priority: band.dataset.priority, index }));
        }
        container.addEventListener("pointerup", (event) => finish(event, false));
        container.addEventListener("pointercancel", (event) => finish(event, true));
        container.addEventListener("keydown", (event) => {
            if (!event.altKey)
                return;
            const card = event.target.closest(".card:not(.readonly)");
            const task = card ? taskOf(card) : undefined;
            if (!task)
                return;
            event.preventDefault();
            const message = refusalFor(task, task.status);
            if (message)
                return onRefuse(message);
            const move = keyMove(task, getTasks(), event.key);
            if (move)
                onMove(move);
        });
        container.addEventListener("focusin", (event) => {
            const card = event.target.closest(".card");
            SpecxBoard.state.focusedId = card?.dataset.id ?? null;
        });
        container.addEventListener("focusout", () => {
            SpecxBoard.state.focusedId = null;
        });
    }
    SpecxBoard.attach = attach;
    /** Give focus back to the card that had it before a redraw. */
    function restoreFocus(container) {
        if (SpecxBoard.state.focusedId)
            cardById(container, SpecxBoard.state.focusedId)?.focus();
    }
    SpecxBoard.restoreFocus = restoreFocus;
})(SpecxBoard || (SpecxBoard = {}));
/// <reference path="types.ts" />
/// <reference path="interaction.ts" />
var SpecxBoard;
(function (SpecxBoard) {
    SpecxBoard.SERVER_HINT = "Could not reach the board server. Run `specx.py board`.";
    SpecxBoard.SAVE_FAILED = "The board could not save the change.";
    /** The request for a move: the URL path and the JSON body (spec section 6.3). */
    function requestFor(move) {
        const path = `/api/tasks/${encodeURIComponent(move.id)}/move`;
        if (move.kind === "queue")
            return { path, body: { status: "todo" } };
        return { path, body: { priority: move.priority, rank: move.rank } };
    }
    SpecxBoard.requestFor = requestFor;
    /** Send a move to the board server. Reject with the server's message when the server refuses it. */
    async function sendMove(move) {
        const request = requestFor(move);
        let response;
        try {
            response = await fetch(request.path, {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(request.body),
            });
        }
        catch {
            throw new Error(SpecxBoard.SERVER_HINT);
        }
        if (response.ok)
            return;
        let message = SpecxBoard.SAVE_FAILED;
        try {
            const data = (await response.json());
            if (data.error?.message)
                message = data.error.message;
        }
        catch {
            // Keep the generic message when the answer is not JSON.
        }
        throw new Error(message);
    }
    SpecxBoard.sendMove = sendMove;
})(SpecxBoard || (SpecxBoard = {}));
/// <reference path="types.ts" />
/// <reference path="render.ts" />
/// <reference path="interaction.ts" />
/// <reference path="api.ts" />
var SpecxBoard;
(function (SpecxBoard) {
    const REFRESH_MS = 3000;
    const FILE_HINT = "Start the board with `specx.py board` and open http://localhost:8787/ to see the tasks.";
    const LOAD_HINT = "Could not load tasks.json. Start the board with `specx.py board`, then refresh.";
    let latest = { tasks: [] };
    let served = false;
    function byId(id) {
        return document.getElementById(id);
    }
    function showNotice(message) {
        const notice = byId("notice");
        notice.textContent = message ?? "";
        notice.style.display = message ? "block" : "none";
    }
    function draw() {
        const lanes = byId("lanes");
        SpecxBoard.renderBoard(lanes, latest, !served);
        SpecxBoard.renderSummary(byId("bar"), byId("legend"), byId("working"), latest.tasks);
        byId("updated").textContent = `Updated ${latest.generatedAt ?? "unknown"}`;
        SpecxBoard.restoreFocus(lanes);
    }
    /** Read tasks.json from the same folder. A page opened from a file cannot read it, so it shows a message. */
    async function load() {
        if (SpecxBoard.state.dragging)
            return;
        if (!served) {
            showNotice(FILE_HINT);
            return;
        }
        try {
            const response = await fetch(`tasks.json?t=${Date.now()}`, { cache: "no-store" });
            if (!response.ok)
                throw new Error(`tasks.json answered ${response.status}`);
            latest = (await response.json());
        }
        catch {
            showNotice(LOAD_HINT);
            return;
        }
        showNotice(null);
        draw();
    }
    async function move(change) {
        showNotice(null);
        try {
            await SpecxBoard.sendMove(change);
        }
        catch (error) {
            showNotice(error instanceof Error ? error.message : SpecxBoard.SAVE_FAILED);
            draw();
            return;
        }
        await load();
    }
    function start() {
        served = location.protocol === "http:" || location.protocol === "https:";
        if (served) {
            SpecxBoard.attach(byId("lanes"), () => latest.tasks, (change) => void move(change), (message) => showNotice(message));
        }
        void load();
        setInterval(() => void load(), REFRESH_MS);
    }
    SpecxBoard.start = start;
})(SpecxBoard || (SpecxBoard = {}));
if (typeof document !== "undefined") {
    SpecxBoard.start();
}
