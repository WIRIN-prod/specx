import { strict as assert } from "node:assert";
import { test } from "node:test";
import { loadBoard } from "./load";

const { board, sandbox } = loadBoard();

test("the page reads the task data from the specx-data element (BOARD-R1)", () => {
  const payload = JSON.stringify({ generatedAt: "2026-12-05T10:00:00Z", tasks: [{ id: "T1", status: "todo" }] });
  sandbox.document = {
    getElementById: (id: string) => (id === "specx-data" ? { textContent: payload } : null),
  };
  const data = board.readData();
  assert.equal(data.generatedAt, "2026-12-05T10:00:00Z");
  assert.equal(data.tasks.length, 1);
  assert.equal(data.tasks[0].id, "T1");
});

test("a page without the data element shows no task", () => {
  sandbox.document = { getElementById: () => null };
  assert.equal(board.readData().tasks.length, 0);
});
