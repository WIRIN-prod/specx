/// <reference path="types.ts" />
/// <reference path="interaction.ts" />
namespace SpecxBoard {
  export const SERVER_HINT = "Could not reach the board server. Run `specx.py board`.";
  export const SAVE_FAILED = "The board could not save the change.";

  /** The request for a move: the URL path and the JSON body (spec section 6.3). */
  export function requestFor(move: Move): { path: string; body: Record<string, unknown> } {
    const path = `/api/tasks/${encodeURIComponent(move.id)}/move`;
    if (move.kind === "queue") return { path, body: { status: "todo" } };
    return { path, body: { priority: move.priority, rank: move.rank } };
  }

  /** Send a move to the board server. Reject with the server's message when the server refuses it. */
  export async function sendMove(move: Move): Promise<void> {
    const request = requestFor(move);
    let response: Response;
    try {
      response = await fetch(request.path, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(request.body),
      });
    } catch {
      throw new Error(SERVER_HINT);
    }
    if (response.ok) return;
    let message = SAVE_FAILED;
    try {
      const data = (await response.json()) as { error?: { message?: string } };
      if (data.error?.message) message = data.error.message;
    } catch {
      // Keep the generic message when the answer is not JSON.
    }
    throw new Error(message);
  }
}
