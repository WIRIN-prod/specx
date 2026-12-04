import { test, expect, type Page } from "@playwright/test";
import { spawn, type ChildProcess } from "node:child_process";
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";

const SPECX_CLI = path.resolve(__dirname, "../../scripts/specx.py");
const BOARD_URL = "http://localhost:8787/";
const SERVER_URL = "http://127.0.0.1:8787/";

interface Row {
  id: string;
  status: string;
  priority?: string;
  rank?: number;
  spec?: string;
  title?: string;
  log?: { time: string; text: string }[];
}

let root = "";
let server: ChildProcess | null = null;

function task(row: Row) {
  return {
    id: row.id,
    title: row.title ?? row.id,
    type: "feature",
    spec: row.spec ?? "auth/spec.md",
    milestone: null,
    status: row.status,
    priority: row.priority ?? "medium",
    rank: row.rank ?? null,
    depends_on: [],
    files: ["src/a.py"],
    agent: null,
    branch: null,
    pr: null,
    updated: null,
    log: [],
  };
}

/** Create one project folder with its tasks and specs. */
function makeProject(rows: Row[], approved: boolean): void {
  root = fs.mkdtempSync(path.join(os.tmpdir(), "specx-e2e-"));
  const dir = path.join(root, ".specx");
  fs.mkdirSync(path.join(dir, "auth"), { recursive: true });
  const status = approved ? "approved" : "draft";
  fs.writeFileSync(path.join(dir, "spec.md"), "# ROOT\n");
  // Validation needs every task ID to appear in its spec.
  const ids = rows.map((r) => r.id).join(" ");
  fs.writeFileSync(path.join(dir, "auth", "spec.md"), `---\nid: AUTH\nstatus: ${status}\n---\n\n# AUTH\n\n${ids}\n`);
  fs.writeFileSync(path.join(dir, "tasks.json"), JSON.stringify({ version: 1, tasks: rows.map(task) }, null, 2));
}

function readTask(id: string): Record<string, unknown> {
  const data = JSON.parse(fs.readFileSync(path.join(root, ".specx", "tasks.json"), "utf8"));
  return data.tasks.find((t: { id: string }) => t.id === id);
}

async function startServer(): Promise<void> {
  server = spawn("python3", [SPECX_CLI, "--root", root, "board"], { stdio: "pipe" });
  for (let i = 0; i < 50; i++) {
    try {
      const response = await fetch(SERVER_URL);
      if (response.ok) return;
    } catch {
      // The server is not up yet.
    }
    await new Promise((resolve) => setTimeout(resolve, 100));
  }
  throw new Error("The board server did not start.");
}

async function stopServer(): Promise<void> {
  if (!server) return;
  const done = new Promise((resolve) => server?.once("exit", resolve));
  server.kill("SIGINT");
  await done;
  server = null;
}

async function openBoard(page: Page): Promise<void> {
  await page.goto(BOARD_URL);
  await expect(page.getByRole("region", { name: "To do" })).toBeVisible();
}

function card(page: Page, id: string) {
  return page.getByRole("article", { name: id, exact: true });
}

function band(page: Page, status: string, priority: string) {
  return page.locator(`[data-status="${status}"][data-priority="${priority}"]`);
}

test.beforeEach(async () => {
  root = "";
});

test.afterEach(async () => {
  await stopServer();
  if (root) fs.rmSync(root, { recursive: true, force: true });
});

test("BOARD-AC1: a drag into another band sets the priority and rank (BOARD-R10, BOARD-R11, BOARD-R27)", async ({ page }) => {
  makeProject(
    [
      { id: "BOARD-T1", status: "todo", priority: "medium", rank: 1 },
      { id: "BOARD-T2", status: "todo", priority: "medium", rank: 2 },
    ],
    true,
  );
  await startServer();
  await openBoard(page);
  await card(page, "BOARD-T2").dragTo(band(page, "todo", "urgent"));
  await expect.poll(() => readTask("BOARD-T2").priority).toBe("urgent");
  expect(readTask("BOARD-T2")).toMatchObject({ priority: "urgent", rank: 1 });
  expect(readTask("BOARD-T1")).toMatchObject({ priority: "medium", rank: 1 });
});

test("BOARD-AC2: a draft with an approved spec moves to To do (BOARD-R12, BOARD-R14)", async ({ page }) => {
  makeProject([{ id: "BOARD-T3", status: "draft" }], true);
  await startServer();
  await openBoard(page);
  await card(page, "BOARD-T3").dragTo(page.getByRole("region", { name: "To do" }));
  await expect.poll(() => readTask("BOARD-T3").status).toBe("todo");
  const log = (readTask("BOARD-T3").log as { text: string }[]).map((e) => e.text);
  expect(log).toContain("status: draft -> todo (board)");
});

test("BOARD-AC3: a draft with a draft spec returns and shows the refusal (BOARD-R12)", async ({ page }) => {
  makeProject([{ id: "BOARD-T4", status: "draft" }], false);
  await startServer();
  await openBoard(page);
  await card(page, "BOARD-T4").dragTo(page.getByRole("region", { name: "To do" }));
  await expect(page.getByRole("alert")).toHaveText("Only a draft task with an approved spec can move to To do.");
  await expect(page.getByRole("region", { name: "Draft" }).getByRole("article", { name: "BOARD-T4", exact: true })).toBeVisible();
  expect(readTask("BOARD-T4").status).toBe("draft");
});

test("BOARD-AC4: a status change from the board is refused and returns the card (BOARD-R13, BOARD-R14)", async ({ page }) => {
  makeProject([{ id: "BOARD-T5", status: "in-progress" }], true);
  await startServer();
  await openBoard(page);
  await card(page, "BOARD-T5").dragTo(page.getByRole("region", { name: "Draft" }));
  await expect(page.getByRole("alert")).toHaveText("Status changes use the command line.");
  await expect(page.getByRole("region", { name: "In progress" }).getByRole("article", { name: "BOARD-T5", exact: true })).toBeVisible();
  expect(readTask("BOARD-T5").status).toBe("in-progress");
});

test("BOARD-AC5: Alt+Up moves a focused card one place in its band (BOARD-R17)", async ({ page }) => {
  makeProject(
    [
      { id: "BOARD-T0", status: "todo", priority: "medium", rank: 1 },
      { id: "BOARD-T1", status: "todo", priority: "medium", rank: 2 },
    ],
    true,
  );
  await startServer();
  await openBoard(page);
  await card(page, "BOARD-T1").focus();
  await page.keyboard.press("Alt+ArrowUp");
  await expect.poll(() => readTask("BOARD-T1").rank).toBe(1);
  expect(readTask("BOARD-T0")).toMatchObject({ rank: 2 });
});

test("BOARD-AC9: opened from a file, every move is disabled and the page says so (BOARD-R1, BOARD-R32)", async ({ page }) => {
  makeProject([{ id: "BOARD-T6", status: "todo", priority: "medium", rank: 1 }], true);
  // Render the board files with the CLI, then stop the server before the page opens.
  await startServer();
  await stopServer();
  await page.goto(`file://${path.join(root, ".specx", "board", "index.html")}`);
  await expect(card(page, "BOARD-T6")).toBeVisible();
  await expect(card(page, "BOARD-T6")).toHaveClass(/readonly/);
  await expect(page.getByRole("alert")).toHaveText("Start the board with `specx.py board` to change priority or order.");
});
