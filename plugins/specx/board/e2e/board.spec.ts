import { expect, test, type Page } from "@playwright/test";
import { execFileSync } from "node:child_process";
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import { pathToFileURL } from "node:url";

// The page is built by specx.py board. These tests build one page per test in a temporary project.
const PLUGIN = path.resolve(__dirname, "..", "..");
const SCRIPT = path.join(PLUGIN, "scripts", "specx.py");
const TEMPLATE = path.join(PLUGIN, "board", "board.html");
const roots: string[] = [];

test.afterAll(() => {
  for (const root of roots) fs.rmSync(root, { recursive: true, force: true });
});

function task(id: string, status: string, extra: Record<string, unknown> = {}) {
  return {
    id,
    title: `${id} title`,
    type: "feature",
    spec: "task-board/spec.md",
    milestone: "BOARD-M1",
    status,
    depends_on: [],
    files: ["src/a.ts"],
    agent: null,
    branch: null,
    pr: null,
    updated: "2026-12-01T00:00:00Z",
    log: [],
    ...extra,
  };
}

// Writes a project with these tasks, runs specx.py board, and returns the page path.
function buildBoard(tasks: object[]): string {
  const root = fs.mkdtempSync(path.join(os.tmpdir(), "specx-board-"));
  roots.push(root);
  const specx = path.join(root, ".specx");
  fs.mkdirSync(path.join(specx, "task-board"), { recursive: true });
  const ids = tasks.map((t) => (t as { id: string }).id).join(" ");
  fs.writeFileSync(path.join(specx, "task-board", "spec.md"), `---\nid: BOARD\nstatus: approved\n---\n# BOARD\n${ids}\n`);
  fs.writeFileSync(path.join(specx, "tasks.json"), JSON.stringify({ version: 1, tasks }, null, 2));
  execFileSync("python3", [SCRIPT, "--root", root, "board"], { stdio: "pipe" });
  return path.join(specx, "board", "board.html");
}

async function openBoard(page: Page, tasks: object[]) {
  await page.goto(pathToFileURL(buildBoard(tasks)).href);
}

const card = (page: Page, id: string) => page.locator(`article[data-id="${id}"]`);
const band = (page: Page, status: string, priority: string) =>
  page.locator(`.band[data-status="${status}"][data-priority="${priority}"]`);

test("AC1 shows each task in its status lane and priority band", async ({ page }) => {
  await openBoard(page, [
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "urgent", rank: 1 }),
  ]);
  await expect(band(page, "todo", "urgent").locator("article")).toHaveAttribute("data-id", "AUTH-T2");
  await expect(band(page, "todo", "medium").locator("article")).toHaveAttribute("data-id", "AUTH-T1");
});

test("AC2 orders a band by rank", async ({ page }) => {
  await openBoard(page, [
    task("AUTH-T1", "todo", { priority: "medium", rank: 2 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 1 }),
  ]);
  await expect(band(page, "todo", "medium").locator("article").first()).toHaveAttribute("data-id", "AUTH-T2");
});

test("AC3 orders the done lane by updated, newest first", async ({ page }) => {
  await openBoard(page, [
    task("AUTH-T1", "done", { updated: "2026-12-01T00:00:00Z" }),
    task("AUTH-T2", "done", { updated: "2026-12-03T00:00:00Z" }),
  ]);
  await expect(band(page, "done", "medium").locator("article").first()).toHaveAttribute("data-id", "AUTH-T2");
});

test("AC4 shows the cancelled lane last and closed", async ({ page }) => {
  await openBoard(page, [task("AUTH-T1", "cancelled")]);
  const details = page.locator("details.cancelled");
  await expect(details.locator("summary")).toHaveText("Cancelled (1)");
  await expect(details).toHaveJSProperty("open", false);
});

test("AC5 links only https and http pull requests", async ({ page }) => {
  await openBoard(page, [
    task("AUTH-T1", "todo", { priority: "medium", rank: 1, pr: "javascript:alert(1)" }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2, pr: "https://example.com/pull/1" }),
  ]);
  await expect(card(page, "AUTH-T1").locator("a")).toHaveCount(0);
  await expect(card(page, "AUTH-T2").locator("a")).toHaveAttribute("href", "https://example.com/pull/1");
});

test("AC6 loads only its own file and makes no network request", async ({ page }) => {
  const requests: string[] = [];
  page.on("request", (req) => {
    if (!req.url().startsWith("file:")) requests.push(req.url());
  });
  await openBoard(page, [task("AUTH-T1", "todo", { priority: "medium", rank: 1 })]);
  await expect(card(page, "AUTH-T1")).toBeVisible();
  expect(requests).toEqual([]);
});

test("AC7 offers no drag and no save: cards are not draggable", async ({ page }) => {
  await openBoard(page, [task("AUTH-T1", "todo", { priority: "medium", rank: 1 })]);
  await expect(card(page, "AUTH-T1")).not.toHaveAttribute("draggable", "true");
});

test("AC8 shows a message when the page has no board data", async ({ page }) => {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "specx-board-"));
  roots.push(dir);
  fs.copyFileSync(TEMPLATE, path.join(dir, "board.html"));
  await page.goto(pathToFileURL(path.join(dir, "board.html")).href);
  await expect(page.locator("#status")).toContainText("No board data");
});

test("AC18 shows the task count and the count of each status in the summary row", async ({ page }) => {
  await openBoard(page, [
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2 }),
    task("AUTH-T3", "done"),
  ]);
  await expect(page.locator("#summary .stat", { hasText: "Total" })).toContainText("3");
  await expect(page.locator("#summary .stat", { hasText: "To do" })).toContainText("2");
  await expect(page.locator("#summary .stat", { hasText: "Done" })).toContainText("1");
});

test("AC19 opens the details of a card with its fields and log", async ({ page }) => {
  await openBoard(page, [
    task("AUTH-T0", "done"),
    task("AUTH-T1", "in-progress", {
      title: "Login form",
      agent: "agent-1",
      depends_on: ["AUTH-T0"],
      files: ["src/login.ts"],
      branch: "specx/auth-t1",
      pr: "https://example.com/pull/7",
      log: [{ time: "2026-12-01T10:00:00Z", text: "status: todo -> in-progress (agent)" }],
    }),
  ]);
  await card(page, "AUTH-T1").click();
  const dialog = page.locator("#details");
  await expect(dialog).toBeVisible();
  await expect(page.locator("#details-title")).toHaveText("AUTH-T1 · Login form");
  await expect(dialog).toContainText("Waits for");
  await expect(dialog).toContainText("AUTH-T0");
  await expect(dialog).toContainText("src/login.ts");
  await expect(dialog).toContainText("specx/auth-t1");
  await expect(dialog.locator("a")).toHaveAttribute("href", "https://example.com/pull/7");
  await expect(dialog).toContainText("status: todo -> in-progress (agent)");
  await page.keyboard.press("Escape");
  await expect(dialog).toBeHidden();
});

test("AC20 opens the details of a focused card with the Enter key", async ({ page }) => {
  await openBoard(page, [task("AUTH-T1", "todo", { priority: "medium", rank: 1 })]);
  await card(page, "AUTH-T1").focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("#details")).toBeVisible();
  await expect(page.locator("#details-title")).toContainText("AUTH-T1");
});
