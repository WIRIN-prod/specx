/// <reference path="types.ts" />
/// <reference path="render.ts" />
/// <reference path="interaction.ts" />
/// <reference path="api.ts" />
namespace SpecxBoard {
  const REFRESH_MS = 3000;
  const FILE_HINT = "Start the board with `specx.py board` to change priority or order.";
  const LOAD_HINT = "Could not load tasks.js. Start the board with `specx.py board`, then refresh.";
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

  /** Load tasks.js by adding a script tag. Skip the load while a drag is active. */
  function load(): void {
    if (state.dragging) return;
    const script = document.createElement("script");
    // Over http, a query string makes the browser fetch the file again.
    script.src = "tasks.js" + (served ? `?t=${Date.now()}` : "");
    script.onload = () => {
      script.remove();
      showNotice(served ? null : FILE_HINT);
      latest = window.SPECX_BOARD ?? { tasks: [] };
      draw();
    };
    script.onerror = () => {
      script.remove();
      showNotice(LOAD_HINT);
    };
    document.body.appendChild(script);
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
    load();
  }

  export function start(): void {
    served = location.protocol === "http:" || location.protocol === "https:";
    if (served) {
      attach(byId("lanes"), () => latest.tasks, (change) => void move(change), (message) => showNotice(message));
    }
    load();
    setInterval(load, REFRESH_MS);
  }
}

if (typeof document !== "undefined") {
  SpecxBoard.start();
}
