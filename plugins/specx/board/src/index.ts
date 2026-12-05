/// <reference path="types.ts" />
/// <reference path="render.ts" />
namespace SpecxBoard {
  /** The task data is inside the page, in the script element with id specx-data. */
  export function readData(): BoardData {
    const element = document.getElementById("specx-data");
    const parsed = element ? (JSON.parse(element.textContent ?? "{}") as BoardData) : { tasks: [] };
    return { generatedAt: parsed.generatedAt, tasks: parsed.tasks ?? [] };
  }

  export function start(): void {
    const data = readData();
    renderBoard(document.getElementById("lanes") as HTMLElement, data);
    renderSummary(
      document.getElementById("bar") as HTMLElement,
      document.getElementById("legend") as HTMLElement,
      document.getElementById("working") as HTMLElement,
      data.tasks,
    );
    document.getElementById("updated")!.textContent = `Updated ${data.generatedAt ?? "unknown"}`;
  }
}

if (typeof document !== "undefined") {
  SpecxBoard.start();
}
