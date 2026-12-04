import { strict as assert } from "node:assert";
import { test } from "node:test";
import { loadBoard } from "./load";

const { board } = loadBoard();

/** Objects made in the sandbox realm compare by value once copied to plain JSON. */
function plain<T>(value: T): T {
  return JSON.parse(JSON.stringify(value)) as T;
}

function task(id: string, extra: Partial<SpecxBoard.Task> = {}): SpecxBoard.Task {
  return { id, status: "todo", priority: "medium", ...extra };
}

test("a done or cancelled task is refused (BOARD-R15)", () => {
  assert.equal(board.refusalFor(task("A", { status: "done" }), "todo"), "Done and cancelled tasks do not move.");
  assert.equal(board.refusalFor(task("A", { status: "cancelled" }), "todo"), "Done and cancelled tasks do not move.");
});

test("a status change other than the queue rule is refused (BOARD-R13, BOARD-R14)", () => {
  assert.equal(board.refusalFor(task("A", { status: "in-progress" }), "draft"), "Status changes use the command line.");
  assert.equal(board.refusalFor(task("A", { status: "todo" }), "draft"), "Status changes use the command line.");
  assert.equal(board.refusalFor(task("A", { status: "draft" }), "in-progress"), "Status changes use the command line.");
});

test("a band move in the same lane and a draft to To do drop are allowed (BOARD-R12)", () => {
  assert.equal(board.refusalFor(task("A", { status: "todo" }), "todo"), null);
  assert.equal(board.refusalFor(task("A", { status: "draft" }), "todo"), null);
});

test("a draft dropped in To do is a queue move; other drops are band moves (BOARD-R10, BOARD-R12)", () => {
  assert.deepEqual(plain(board.moveFor(task("A", { status: "draft" }), { status: "todo", priority: "high", index: 0 })),
    { kind: "queue", id: "A" });
  assert.deepEqual(plain(board.moveFor(task("A"), { status: "todo", priority: "urgent", index: 1 })),
    { kind: "band", id: "A", priority: "urgent", rank: 2 });
});

test("the drop index counts the cards above the pointer (BOARD-R11)", () => {
  assert.equal(board.dropIndex([10, 30, 50], 5), 0);
  assert.equal(board.dropIndex([10, 30, 50], 35), 2);
  assert.equal(board.dropIndex([10, 30, 50], 99), 3);
});

test("Alt+Up and Alt+Down move a card one place in its band (BOARD-R17)", () => {
  const a = task("A", { rank: 1 });
  const b = task("B", { rank: 2 });
  assert.deepEqual(plain(board.keyMove(b, [a, b], "ArrowUp")), { kind: "band", id: "B", priority: "medium", rank: 1 });
  assert.equal(board.keyMove(a, [a, b], "ArrowUp"), null);
  assert.deepEqual(plain(board.keyMove(a, [a, b], "ArrowDown")), { kind: "band", id: "A", priority: "medium", rank: 2 });
});

test("Alt+Left and Alt+Right move a card to the band above or below (BOARD-R18)", () => {
  const a = task("A", { rank: 1 });
  const urgent = task("U", { rank: 1, priority: "urgent" });
  assert.deepEqual(plain(board.keyMove(a, [a, urgent], "ArrowLeft")), { kind: "band", id: "A", priority: "high", rank: 1 });
  assert.equal(board.keyMove(urgent, [a, urgent], "ArrowLeft"), null);
  assert.deepEqual(plain(board.keyMove(a, [a], "ArrowRight")), { kind: "band", id: "A", priority: "low", rank: 1 });
});
