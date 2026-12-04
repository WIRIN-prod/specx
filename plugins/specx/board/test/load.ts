import * as fs from "node:fs";
import * as path from "node:path";
import * as vm from "node:vm";

export interface LoadedBoard {
  board: typeof SpecxBoard;
  /** The sandbox global. Set `document` here before a test renders cards. */
  sandbox: Record<string, unknown>;
}

/** Load the compiled page script (index.js) into a sandbox without a document, so it does not start. */
export function loadBoard(): LoadedBoard {
  const sandbox: Record<string, unknown> = {};
  vm.createContext(sandbox);
  const file = path.join(__dirname, "..", "..", "index.js");
  vm.runInContext(fs.readFileSync(file, "utf8"), sandbox);
  return { board: sandbox.SpecxBoard as typeof SpecxBoard, sandbox };
}
