import { strict as assert } from "node:assert";
import { test } from "node:test";
import { loadBoard } from "./load";
import { FakeNode, fakeDocument } from "./fake-dom";

const { board, sandbox } = loadBoard();
sandbox.document = fakeDocument;

function task(id: string, extra: Partial<SpecxBoard.Task> = {}): SpecxBoard.Task {
  return { id, status: "todo", ...extra };
}

test("ranked tasks come first in rank order, then unranked tasks in file order (BOARD-R5, BOARD-R8)", () => {
  const tasks = [task("A", { rank: 2 }), task("B"), task("C", { rank: 1 }), task("D")];
  assert.deepEqual(board.rankOrder(tasks).map((t) => t.id), ["C", "A", "B", "D"]);
});

test("a task without a priority is medium (BOARD-R3)", () => {
  assert.equal(board.priorityOf(task("A")), "medium");
  assert.deepEqual(board.bandOf([task("A")], "todo", "medium").map((t) => t.id), ["A"]);
});

test("the done lane lists the newest update first (BOARD-R9)", () => {
  const tasks = [
    task("OLD", { status: "done", updated: "2026-12-01T10:00:00Z" }),
    task("NEW", { status: "done", updated: "2026-12-03T10:00:00Z" }),
  ];
  assert.deepEqual(board.bandOf(tasks, "done", "medium").map((t) => t.id), ["NEW", "OLD"]);
});

test("each lane shows four priority bands, and cancelled tasks form one last lane (BOARD-R6, BOARD-R7)", () => {
  const container = new FakeNode("main") as unknown as HTMLElement;
  board.renderBoard(container, { tasks: [task("A", { priority: "urgent", rank: 1 })] }, false);
  const nodes = (container as unknown as FakeNode).children;
  assert.equal(nodes.length, 7);
  assert.equal(nodes[6].tagName, "details");
  const todoLane = nodes[1];
  const bands = todoLane.children.filter((c) => c.className === "band");
  assert.deepEqual(bands.map((b) => b.dataset.priority), ["urgent", "high", "medium", "low"]);
  assert.equal(bands[0].children.filter((c) => c.className.startsWith("card")).length, 1);
});

test("cards in a band appear in rank order (BOARD-R8)", () => {
  const container = new FakeNode("main") as unknown as HTMLElement;
  board.renderBoard(container, { tasks: [task("T2", { rank: 2 }), task("T1", { rank: 1 })] }, false);
  const todoLane = (container as unknown as FakeNode).children[1];
  const band = todoLane.children.find((c) => c.dataset.priority === "medium") as FakeNode;
  assert.deepEqual(band.children.filter((c) => c.className.startsWith("card")).map((c) => c.dataset.id), ["T1", "T2"]);
});
