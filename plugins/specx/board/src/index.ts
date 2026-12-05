/// <reference path="types.ts" />
/// <reference path="render.ts" />
/// <reference path="interaction.ts" />
/// <reference path="api.ts" />
namespace SpecxBoard {
  const REFRESH_MS = 3000;
  const FILE_HINT = "Start the board with `specx.py board` and open http://localhost:8787/ to see the tasks.";
  const LOAD_HINT = "Could not load tasks.json. Start the board with `specx.py board`, then refresh.";
  let latest: BoardData = { tasks: [] };
  let served = false;

  function byId<T extends HTMLElement>(id: string): T {
    return document.getElementById(id) as T;
  }

  function showNotice(message: string | null): void {
    const notice = byId<HTMLElement>("notice");
    notice.textContent = message ?? "";
    notice.style.display = message ? "block" : "none";
  }

  function draw(): void {
    const lanes = byId<HTMLElement>("lanes");
    renderBoard(lanes, latest, !served);
    renderSummary(byId("bar"), byId("legend"), byId("working"), latest.tasks);
    byId("updated").textContent = `Updated ${latest.generatedAt ?? "unknown"}`;
    restoreFocus(lanes);
  }

  /** Read tasks.json from the same folder. A page opened from a file cannot read it, so it shows a message. */
  async function load(): Promise<void> {
    if (state.dragging) return;
    if (!served) {
      showNotice(FILE_HINT);
      return;
    }
    try {
      const response = await fetch(`tasks.json?t=${Date.now()}`, { cache: "no-store" });
      if (!response.ok) throw new Error(`tasks.json answered ${response.status}`);
      latest = (await response.json()) as BoardData;
    } catch {
      showNotice(LOAD_HINT);
      return;
    }
    showNotice(null);
    draw();
  }

  async function move(change: Move): Promise<void> {
    showNotice(null);
    try {
      await sendMove(change);
    } catch (error) {
      showNotice(error instanceof Error ? error.message : SAVE_FAILED);
      draw();
      return;
    }
    await load();
  }

  export function start(): void {
    served = location.protocol === "http:" || location.protocol === "https:";
    if (served) {
      attach(byId("lanes"), () => latest.tasks, (change) => void move(change), (message) => showNotice(message));
    }
    void load();
    setInterval(() => void load(), REFRESH_MS);
  }
}

if (typeof document !== "undefined") {
  SpecxBoard.start();
}
