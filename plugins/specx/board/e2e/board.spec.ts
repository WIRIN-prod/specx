import { expect, test, type Page } from "@playwright/test";
import * as fs from "node:fs";
import * as os from "node:os";
import * as path from "node:path";
import { pathToFileURL } from "node:url";

const BOARD = pathToFileURL(path.resolve(__dirname, "..", "board.html")).href;

type Files = Record<string, string>;

// Runs in the page before its scripts. It replaces the folder picker with an in-memory folder that
// uses the same calls as the real File System Access API.
function installFolder(options: { initial: Files; withPicker: boolean }) {
  const w = window as any;
  const { initial, withPicker } = options;
  const store: Record<string, { text: string; mtime: number }> = {};
  for (const [name, text] of Object.entries(initial)) store[name] = { text, mtime: 1 };
  w.__specxWrite = (name: string, text: string) => {
    store[name] = { text, mtime: (store[name]?.mtime ?? 0) + 1 };
  };
  w.__specxRead = (name: string) => (store[name] ? store[name].text : null);
  const fileHandle = (name: string): any => ({
    kind: "file",
    name: name.split("/").pop(),
    async getFile() {
      if (!store[name]) throw new DOMException("missing", "NotFoundError");
      return { lastModified: store[name].mtime, text: async () => store[name].text };
    },
    async createWritable() {
      let pending = "";
      return {
        async write(text: string) { pending = text; },
        async close() { w.__specxWrite(name, pending); },
      };
    },
  });
  const folder = (prefix: string): any => ({
    kind: "directory",
    name: prefix ? prefix.split("/").pop() : ".specx",
    async getFileHandle(name: string, options?: { create?: boolean }) {
      const full = prefix ? `${prefix}/${name}` : name;
      if (!store[full]) {
        if (!options?.create) throw new DOMException("missing", "NotFoundError");
        store[full] = { text: "", mtime: 0 };
      }
      return fileHandle(full);
    },
    async getDirectoryHandle(name: string, _options?: { create?: boolean }) {
      return folder(prefix ? `${prefix}/${name}` : name);
    },
    async queryPermission() { return "granted"; },
    async requestPermission() { return "granted"; },
  });
  if (withPicker) {
    w.showDirectoryPicker = async () => folder("");
  } else {
    delete w.showDirectoryPicker;
  }
}

function task(id: string, status: string, extra: Record<string, unknown> = {}) {
  return {
    id,
    title: `${id} title`,
    type: "feature",
    spec: "task-board/spec.md",
    milestone: "BOARD-M1",
    status,
    depends_on: [],
    files: [],
    agent: null,
    branch: null,
    pr: null,
    updated: "2026-12-01T00:00:00Z",
    log: [],
    ...extra,
  };
}

function project(tasks: object[], specStatus = "approved"): Files {
  return {
    "tasks.json": JSON.stringify({ version: 1, tasks }, null, 2),
    "task-board/spec.md": `---\nid: BOARD\nstatus: ${specStatus}\n---\n# BOARD\n`,
  };
}

async function openFolder(page: Page, files: Files) {
  await page.addInitScript(installFolder, { initial: files, withPicker: true });
  await page.goto(BOARD);
  await page.getByRole("button", { name: "Open .specx folder" }).click();
  await expect(page.locator("#status")).toContainText("Live");
}

const card = (page: Page, id: string) => page.locator(`article[data-id="${id}"]`);
const band = (page: Page, status: string, priority: string) =>
  page.locator(`.band[data-status="${status}"][data-priority="${priority}"]`);

async function readTasks(page: Page): Promise<any[]> {
  return page.evaluate(() => JSON.parse((window as any).__specxRead("tasks.json")).tasks);
}

test("AC1 shows each task in its status lane and priority band", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "urgent", rank: 1 }),
  ]));
  await expect(band(page, "todo", "urgent").locator("article")).toHaveAttribute("data-id", "AUTH-T2");
  await expect(band(page, "todo", "medium").locator("article")).toHaveAttribute("data-id", "AUTH-T1");
});

test("AC2 orders a band by rank", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 2 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 1 }),
  ]));
  await expect(band(page, "todo", "medium").locator("article").first()).toHaveAttribute("data-id", "AUTH-T2");
});

test("AC3 orders the done lane by updated, newest first", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "done", { updated: "2026-12-01T00:00:00Z" }),
    task("AUTH-T2", "done", { updated: "2026-12-03T00:00:00Z" }),
  ]));
  await expect(band(page, "done", "medium").locator("article").first()).toHaveAttribute("data-id", "AUTH-T2");
});

test("AC4 shows the cancelled lane last and closed", async ({ page }) => {
  await openFolder(page, project([task("AUTH-T1", "cancelled")]));
  const details = page.locator("details.cancelled");
  await expect(details.locator("summary")).toHaveText("Cancelled (1)");
  await expect(details).toHaveJSProperty("open", false);
});

test("AC5 links only https and http pull requests", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { pr: "https://example.com/pull/1", priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { pr: "javascript:alert(1)", priority: "medium", rank: 2 }),
  ]));
  await expect(card(page, "AUTH-T1").locator("a")).toHaveAttribute("href", "https://example.com/pull/1");
  await expect(card(page, "AUTH-T2").locator("a")).toHaveCount(0);
});

test("AC6 moves an approved draft into To do and makes no network request", async ({ page }) => {
  const requests: string[] = [];
  page.on("request", (request) => requests.push(request.url()));
  await openFolder(page, project([task("AUTH-T1", "draft", { priority: "medium", rank: 1 })]));
  await card(page, "AUTH-T1").dragTo(band(page, "todo", "medium"));
  await expect.poll(async () => (await readTasks(page))[0].status).toBe("todo");
  expect(requests.filter((url) => url.startsWith("http"))).toEqual([]);
});

test("AC7 refuses to queue a draft whose spec is not approved", async ({ page }) => {
  await openFolder(page, project([task("AUTH-T1", "draft", { priority: "medium", rank: 1 })], "draft"));
  await card(page, "AUTH-T1").dragTo(band(page, "todo", "medium"));
  await expect(page.locator("#toast")).toHaveText("Only a draft task with an approved spec can move to To do.");
  expect((await readTasks(page))[0].status).toBe("draft");
});

test("AC8 writes a new priority and rank, and logs the change", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2 }),
  ]));
  await card(page, "AUTH-T2").dragTo(band(page, "todo", "urgent"));
  await expect.poll(async () => (await readTasks(page)).find((t) => t.id === "AUTH-T2").priority).toBe("urgent");
  const moved = (await readTasks(page)).find((t) => t.id === "AUTH-T2");
  expect(moved.rank).toBe(1);
  expect(moved.log.map((entry: { text: string }) => entry.text)).toContain("priority: medium -> urgent (board)");
});

test("AC9 shows a change made in board/tasks.js within 4 seconds, with the folder open", async ({ page }) => {
  const dir = makeBoardFolder(project([task("AUTH-T1", "todo", { priority: "medium", rank: 1 })]));
  await page.addInitScript(installFolder, { initial: {}, withPicker: true });
  await page.goto(pathToFileURL(path.join(dir, "board.html")).href);
  await page.getByRole("button", { name: "Open .specx folder" }).click();
  await expect(card(page, "AUTH-T1")).toBeVisible();
  const changed = project([task("AUTH-T1", "todo", { priority: "medium", rank: 1, title: "Changed by agent" })]);
  fs.writeFileSync(path.join(dir, "tasks.js"), `window.SPECX_TASKS = ${changed["tasks.json"]};\n`);
  await expect(card(page, "AUTH-T1")).toContainText("Changed by agent", { timeout: 4000 });
});

test("AC10 keeps the change of another writer when a move finds the file changed", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2 }),
  ]));
  const external = project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 1, title: "External title" }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2 }),
  ]);
  await page.evaluate((text) => (window as any).__specxWrite("tasks.json", text), external["tasks.json"]);
  await card(page, "AUTH-T2").dragTo(band(page, "todo", "urgent"));
  // Either the move is refused, or it runs on the new content. The other writer's title stays.
  await expect.poll(async () => (await readTasks(page))[0].title).toBe("External title");
});

test("AC12 keeps a read-only view without the picker and offers no save", async ({ page }) => {
  await page.addInitScript(installFolder, { initial: {}, withPicker: false });
  await page.goto(BOARD);
  await page.locator("#open-file").setInputFiles({
    name: "tasks.json",
    mimeType: "application/json",
    buffer: Buffer.from(project([task("AUTH-T1", "todo", { priority: "urgent", rank: 1 })])["tasks.json"]),
  });
  await expect(card(page, "AUTH-T1")).toBeVisible();
  await expect(page.getByRole("button", { name: "Open .specx folder" })).toBeHidden();
});

test("AC13 moves a card with Alt and the arrow keys", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2 }),
  ]));
  await card(page, "AUTH-T1").focus();
  await page.keyboard.press("Alt+ArrowDown");
  await expect.poll(async () => (await readTasks(page)).find((t) => t.id === "AUTH-T1").rank).toBe(2);
  expect((await readTasks(page)).find((t) => t.id === "AUTH-T2").rank).toBe(1);
});

test("AC14 refuses to move a done task", async ({ page }) => {
  await openFolder(page, project([task("AUTH-T1", "done")]));
  await card(page, "AUTH-T1").dragTo(band(page, "todo", "medium"));
  await expect(page.locator("#toast")).toHaveText("Done and cancelled tasks do not move.");
  expect((await readTasks(page))[0].status).toBe("done");
});

// A real folder layout for the no-prompt tests: board.html and tasks.js side by side, as in .specx/board/.
const boardFolders: string[] = [];
test.afterAll(() => {
  for (const dir of boardFolders) fs.rmSync(dir, { recursive: true, force: true });
});

function makeBoardFolder(files: Files): string {
  const dir = fs.mkdtempSync(path.join(os.tmpdir(), "specx-board-"));
  boardFolders.push(dir);
  fs.copyFileSync(path.resolve(__dirname, "..", "board.html"), path.join(dir, "board.html"));
  fs.writeFileSync(path.join(dir, "tasks.js"), `window.SPECX_TASKS = ${files["tasks.json"]};\n`);
  return dir;
}

test("AC15 shows board/tasks.js with no folder prompt", async ({ page }) => {
  const dir = makeBoardFolder(project([task("AUTH-T1", "todo", { priority: "urgent", rank: 1 })]));
  await page.goto(pathToFileURL(path.join(dir, "board.html")).href);
  await expect(card(page, "AUTH-T1")).toBeVisible();
  await expect(page.locator("#status")).toContainText("Showing board/tasks.js");
});

test("AC16 shows a change written to board/tasks.js within 4 seconds", async ({ page }) => {
  const dir = makeBoardFolder(project([task("AUTH-T1", "todo", { priority: "medium", rank: 1 })]));
  await page.goto(pathToFileURL(path.join(dir, "board.html")).href);
  await expect(card(page, "AUTH-T1")).toBeVisible();
  const changed = project([task("AUTH-T1", "todo", { priority: "medium", rank: 1, title: "Changed in tasks.js" })]);
  fs.writeFileSync(path.join(dir, "tasks.js"), `window.SPECX_TASKS = ${changed["tasks.json"]};\n`);
  await expect(card(page, "AUTH-T1")).toContainText("Changed in tasks.js", { timeout: 4000 });
});

test("AC17 writes board/tasks.js with the same data on every move", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2 }),
  ]));
  await card(page, "AUTH-T2").dragTo(band(page, "todo", "urgent"));
  await expect.poll(async () => (await readTasks(page)).find((t) => t.id === "AUTH-T2").priority).toBe("urgent");
  const written = await page.evaluate(() => (window as any).__specxRead("board/tasks.js"));
  expect(written.startsWith("window.SPECX_TASKS = ")).toBe(true);
  const data = JSON.parse(written.slice("window.SPECX_TASKS = ".length, -2));
  expect(data.tasks.find((t: { id: string }) => t.id === "AUTH-T2").priority).toBe("urgent");
});

test("AC18 shows the task count and the count of each status in the summary row", async ({ page }) => {
  await openFolder(page, project([
    task("AUTH-T1", "todo", { priority: "medium", rank: 1 }),
    task("AUTH-T2", "todo", { priority: "medium", rank: 2 }),
    task("AUTH-T3", "done"),
  ]));
  await expect(page.locator("#summary .stat", { hasText: "Total" })).toContainText("3");
  await expect(page.locator("#summary .stat", { hasText: "To do" })).toContainText("2");
  await expect(page.locator("#summary .stat", { hasText: "Done" })).toContainText("1");
});

test("AC19 opens the details of a card with its fields and log", async ({ page }) => {
  await openFolder(page, project([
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
  ]));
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
  await openFolder(page, project([task("AUTH-T1", "todo", { priority: "medium", rank: 1 })]));
  await card(page, "AUTH-T1").focus();
  await page.keyboard.press("Enter");
  await expect(page.locator("#details")).toBeVisible();
  await expect(page.locator("#details-title")).toContainText("AUTH-T1");
});
