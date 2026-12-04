---
name: board
description: Open the SpecX board in the browser to see the current task list and its live status. Rebuilds the board files first. Use for /specx:board.
---

# SpecX board

Board opens the task board for this project. It writes no spec, no task, and no code. The board page reloads its data every few seconds while it is open, so it shows live status.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Stop on any problem and show it. Run `/specx:init` first if `.specx` is missing.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . render`. It prints the board path.
3. Open that path in the user's browser.
   - Linux: run `xdg-open <path>`.
   - macOS: run `open <path>`.
   - If neither command exists, show the path and tell the user to open it.
4. Read `.specx/tasks.json`. Show the count of tasks for each status, and the IDs of the tasks in progress and blocked.
5. Tell the user that the page updates while it is open. Tell the user to reload the page if it shows the message that `tasks.js` could not load.

## Rules for board

- Board never changes a task. Use `/specx:execute` or `specx.py task set` for that.
- Board opens only the generated page `.specx/board/index.html`.
