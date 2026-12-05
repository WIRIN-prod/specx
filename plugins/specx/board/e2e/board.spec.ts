import { test, expect } from "@playwright/test";
import { execFileSync } from "node:child_process";
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";

const SPECX_CLI = path.resolve(__dirname, "../../scripts/specx.py");

interface Row {
  id: string;
  status: string;
  priority?: string;
  rank?: number;
  title?: string;
  updated?: string;
  pr?: string;
}

let root = "";

function task(row: Row) {
  return {
    id: row.id,
    title: row.title ?? row.id,
    type: "feature",
    spec: "auth/spec.md",
    milestone: null,
    status: row.status,
    priority: row.priority ?? "medium",
    rank: row.rank ?? null,
    depends_on: [],
    files: ["src/a.py"],
    agent: null,
    branch: null,
    pr: row.pr ?? null,
    updated: row.updated ?? null,
    log: [],
  };
}

/** Create one project folder, write its tasks, and render the board page with the CLI. */
function makeBoard(rows: Row[]): string {
  root = fs.mkdtempSync(path.join(os.tmpdir(), "specx-e2e-"));
  const dir = path.join(root, ".specx");
  fs.mkdirSync(path.join(dir, "auth"), { recursive: true });
  fs.writeFileSync(path.join(dir, "spec.md"), "# ROOT\n");
  // Validation needs every task ID to appear in its spec.
  fs.writeFileSync(path.join(dir, "auth", "spec.md"), `---\nid: AUTH\nstatus: approved\n---\n\n${rows.map((r) => r.id).join(" ")}\n`);
  fs.writeFileSync(path.join(dir, "tasks.json"), JSON.stringify({ version: 1, tasks: rows.map(task) }, null, 2));
  execFileSync("python3", [SPECX_CLI, "--root", root, "render"]);
  return path.join(dir, "board", "index.html");
}

function card(page: import("@playwright/test").Page, id: string) {
  return page.getByRole("article", { name: id, exact: true });
}

test.afterEach(() => {
  if (root) fs.rmSync(root, { recursive: true, force: true });
  root = "";
});

test("BOARD-AC1: the page opens from a file and shows each task in its lane and band (BOARD-R1, BOARD-R6, BOARD-R7)", async ({ page }) => {
  const file = makeBoard([
    { id: "BOARD-T1", status: "todo", priority: "medium", rank: 1 },
    { id: "BOARD-T2", status: "todo", priority: "urgent", rank: 1 },
  ]);
  await page.goto(`file://${file}`);
  await expect(page.getByRole("region", { name: "To do" })).toBeVisible();
  await expect(page.locator('[data-status="todo"][data-priority="urgent"]').getByRole("article", { name: "BOARD-T2" })).toBeVisible();
  await expect(page.locator('[data-status="todo"][data-priority="medium"]').getByRole("article", { name: "BOARD-T1" })).toBeVisible();
});

test("BOARD-AC2: cards in a band show in rank order (BOARD-R8)", async ({ page }) => {
  const file = makeBoard([
    { id: "BOARD-T2", status: "todo", priority: "medium", rank: 2 },
    { id: "BOARD-T1", status: "todo", priority: "medium", rank: 1 },
  ]);
  await page.goto(`file://${file}`);
  const band = page.locator('[data-status="todo"][data-priority="medium"]');
  await expect(band.getByRole("article").first()).toHaveAccessibleName("BOARD-T1");
  await expect(band.getByRole("article").last()).toHaveAccessibleName("BOARD-T2");
});

test("BOARD-AC3: the done lane lists the newest update first (BOARD-R9)", async ({ page }) => {
  const file = makeBoard([
    { id: "BOARD-OLD", status: "done", updated: "2026-12-01T10:00:00Z" },
    { id: "BOARD-NEW", status: "done", updated: "2026-12-03T10:00:00Z" },
  ]);
  await page.goto(`file://${file}`);
  const band = page.locator('[data-status="done"][data-priority="medium"]');
  await expect(band.getByRole("article").first()).toHaveAccessibleName("BOARD-NEW");
});

test("BOARD-AC4: cancelled tasks sit in one collapsed lane at the end (BOARD-R6)", async ({ page }) => {
  const file = makeBoard([{ id: "BOARD-X1", status: "cancelled" }]);
  await page.goto(`file://${file}`);
  const lane = page.locator("details.cancelled-lane");
  await expect(lane.locator("summary")).toHaveText("Cancelled (1)");
  await expect(lane).toHaveJSProperty("open", false);
});

test("BOARD-AC5: a PR value that is not a web link shows as text (BOARD-R31)", async ({ page }) => {
  const file = makeBoard([
    { id: "BOARD-P1", status: "in-review", pr: "https://github.com/WIRIN-prod/specx/pull/1" },
    { id: "BOARD-P2", status: "in-review", pr: "javascript:alert(1)" },
  ]);
  await page.goto(`file://${file}`);
  await expect(card(page, "BOARD-P1").getByRole("link", { name: "Pull request" })).toHaveAttribute("href", "https://github.com/WIRIN-prod/specx/pull/1");
  await expect(card(page, "BOARD-P2").getByRole("link")).toHaveCount(0);
});

test("BOARD-AC6: the page makes no network request and cannot move a card (BOARD-R19, BOARD-R30)", async ({ page }) => {
  const file = makeBoard([{ id: "BOARD-T1", status: "draft", priority: "medium", rank: 1 }]);
  const requests: string[] = [];
  page.on("request", (request) => requests.push(request.url()));
  await page.goto(`file://${file}`);
  await expect(card(page, "BOARD-T1")).toBeVisible();
  await card(page, "BOARD-T1").dragTo(page.locator('[data-status="todo"][data-priority="medium"]'));
  expect(requests.filter((url) => !url.startsWith("file://"))).toEqual([]);
  expect(fs.readFileSync(path.join(root, ".specx", "tasks.json"), "utf8")).toContain('"status": "draft"');
});
