import { strict as assert } from "node:assert";
import { test } from "node:test";
import { loadBoard } from "./load";
import { FakeNode, fakeDocument } from "./fake-dom";

const { board, sandbox } = loadBoard();
sandbox.document = fakeDocument;

test("every board text is set with textContent, and markup stays text (BOARD-R30)", () => {
  const hostile = '<img src=x onerror="alert(1)"><b>bold</b>';
  const container = new FakeNode("main") as unknown as HTMLElement;
  board.renderBoard(container, { tasks: [{ id: "T1", title: hostile, status: "todo", pr: "javascript:alert(1)" }] }, false);
  const lane = (container as unknown as FakeNode).children[1];
  const band = lane.children.find((c) => c.dataset.priority === "medium") as FakeNode;
  const card = band.children.find((c) => c.className.startsWith("card")) as FakeNode;
  const title = card.children.find((c) => c.className === "title") as FakeNode;
  assert.equal(title.textContent, hostile);
  assert.equal(title.children.length, 0);
  const links = card.children.flatMap((c) => c.children.filter((x) => x.tagName === "a"));
  assert.equal(links.length, 0, "a javascript: PR must not become a link");
});
