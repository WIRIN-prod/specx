/// <reference path="types.ts" />
/// <reference path="render.ts" />
namespace SpecxBoard {
  export const REFUSED_DONE = "Done and cancelled tasks do not move.";
  export const REFUSED_STATUS = "Status changes use the command line.";
  const DRAG_START_PX = 4;

  /** A move the page sends. A band move sets priority and rank. A queue move sets status to todo. */
  export type Move = { kind: "band"; id: string; priority: Priority; rank: number } | { kind: "queue"; id: string };

  export interface Target {
    status: Status;
    priority: Priority;
    index: number;
  }

  /** Shared state. The page does not redraw while a drag or a focused card is active. */
  export const state: { dragging: boolean; focusedId: string | null } = { dragging: false, focusedId: null };

  /** The refusal message for a drop into a status, or null when the page may send the move. */
  export function refusalFor(task: Task, targetStatus: Status): string | null {
    if (task.status === "done" || task.status === "cancelled") return REFUSED_DONE;
    if (targetStatus === task.status) return null;
    if (task.status === "draft" && targetStatus === "todo") return null; // the server checks the spec (BOARD-R12)
    return REFUSED_STATUS;
  }

  /** The move for a drop. A draft card dropped in To do is a queue move (BOARD-R12). */
  export function moveFor(task: Task, target: Target): Move {
    if (task.status === "draft" && target.status === "todo") return { kind: "queue", id: task.id };
    return { kind: "band", id: task.id, priority: target.priority, rank: target.index + 1 };
  }

  /** The index of a drop: the number of other cards whose centre is above the pointer. */
  export function dropIndex(centres: number[], pointerY: number): number {
    return centres.filter((centre) => pointerY > centre).length;
  }

  /** The move for an Alt+arrow key, or null when the card cannot move that way (BOARD-R17, BOARD-R18). */
  export function keyMove(task: Task, tasks: Task[], key: string): Move | null {
    const priority = priorityOf(task);
    if (key === "ArrowUp" || key === "ArrowDown") {
      const members = bandOf(tasks, task.status, priority);
      const at = members.indexOf(task);
      const to = key === "ArrowUp" ? at - 1 : at + 1;
      if (at < 0 || to < 0 || to >= members.length) return null;
      return { kind: "band", id: task.id, priority, rank: to + 1 };
    }
    if (key === "ArrowLeft" || key === "ArrowRight") {
      const from = PRIORITIES.indexOf(priority);
      const next = key === "ArrowLeft" ? from - 1 : from + 1;
      if (next < 0 || next >= PRIORITIES.length) return null;
      const at = bandOf(tasks, task.status, priority).indexOf(task);
      const size = bandOf(tasks, task.status, PRIORITIES[next]).filter((t) => t !== task).length;
      return { kind: "band", id: task.id, priority: PRIORITIES[next], rank: Math.min(at + 1, size + 1) };
    }
    return null;
  }

  function cardById(container: HTMLElement, id: string): HTMLElement | null {
    return container.querySelector<HTMLElement>(`.card[data-id="${CSS.escape(id)}"]`);
  }

  /** Wire pointer drag, keyboard moves, and focus memory to the lanes. */
  export function attach(
    container: HTMLElement,
    getTasks: () => Task[],
    onMove: (move: Move) => void,
    onRefuse: (message: string) => void,
  ): void {
    let drag: { card: HTMLElement; task: Task; startX: number; startY: number; moved: boolean; ghost: HTMLElement | null } | null = null;

    function taskOf(card: HTMLElement): Task | undefined {
      return getTasks().find((t) => t.id === card.dataset.id);
    }

    function bandAt(x: number, y: number): HTMLElement | null {
      const under = document.elementFromPoint(x, y);
      return (under?.closest(".band") as HTMLElement | null) ?? null;
    }

    container.addEventListener("pointerdown", (event) => {
      const card = (event.target as HTMLElement).closest(".card:not(.readonly)") as HTMLElement | null;
      const task = card ? taskOf(card) : undefined;
      if (!card || !task || event.button !== 0) return;
      drag = { card, task, startX: event.clientX, startY: event.clientY, moved: false, ghost: null };
    });

    container.addEventListener("pointermove", (event) => {
      if (!drag) return;
      if (!drag.moved) {
        if (Math.hypot(event.clientX - drag.startX, event.clientY - drag.startY) < DRAG_START_PX) return;
        drag.moved = true;
        state.dragging = true;
        drag.card.classList.add("dragging");
        const ghost = drag.card.cloneNode(true) as HTMLElement;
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

    function finish(event: PointerEvent, cancelled: boolean): void {
      if (!drag) return;
      const current = drag;
      drag = null;
      current.card.classList.remove("dragging");
      current.ghost?.remove();
      document.querySelectorAll(".band.drop-target").forEach((b) => b.classList.remove("drop-target"));
      state.dragging = false;
      if (cancelled || !current.moved) return;
      const band = cancelled ? null : bandAt(event.clientX, event.clientY);
      if (!band || !band.dataset.status || !band.dataset.priority) return;
      const status = band.dataset.status as Status;
      const message = refusalFor(current.task, status);
      if (message) return onRefuse(message);
      const others = Array.from(band.querySelectorAll<HTMLElement>(".card")).filter((c) => c !== current.card);
      const centres = others.map((c) => {
        const box = c.getBoundingClientRect();
        return box.top + box.height / 2;
      });
      const index = dropIndex(centres, event.clientY);
      onMove(moveFor(current.task, { status, priority: band.dataset.priority as Priority, index }));
    }

    container.addEventListener("pointerup", (event) => finish(event, false));
    container.addEventListener("pointercancel", (event) => finish(event, true));

    container.addEventListener("keydown", (event) => {
      if (!event.altKey) return;
      const card = (event.target as HTMLElement).closest(".card:not(.readonly)") as HTMLElement | null;
      const task = card ? taskOf(card) : undefined;
      if (!task) return;
      event.preventDefault();
      const message = refusalFor(task, task.status);
      if (message) return onRefuse(message);
      const move = keyMove(task, getTasks(), event.key);
      if (move) onMove(move);
    });

    container.addEventListener("focusin", (event) => {
      const card = (event.target as HTMLElement).closest(".card") as HTMLElement | null;
      state.focusedId = card?.dataset.id ?? null;
    });
    container.addEventListener("focusout", () => {
      state.focusedId = null;
    });
  }

  /** Give focus back to the card that had it before a redraw. */
  export function restoreFocus(container: HTMLElement): void {
    if (state.focusedId) cardById(container, state.focusedId)?.focus();
  }
}
