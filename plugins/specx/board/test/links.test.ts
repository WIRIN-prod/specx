import { strict as assert } from "node:assert";
import { test } from "node:test";
import { loadBoard } from "./load";

const { board } = loadBoard();

test("a PR value is a link only for http and https (BOARD-R31)", () => {
  assert.equal(board.safeLink("https://github.com/x/y/pull/1"), "https://github.com/x/y/pull/1");
  assert.equal(board.safeLink("http://example.test/pr"), "http://example.test/pr");
  assert.equal(board.safeLink("javascript:alert(1)"), null);
  assert.equal(board.safeLink(" https://example.test"), null);
  assert.equal(board.safeLink("PR 12"), null);
  assert.equal(board.safeLink(undefined), null);
  assert.equal(board.safeLink(null), null);
});
