---
name: board
description: Open the SpecX board in the browser to see the current task list and its live status. Rebuilds the board files first. Use for /specx:board.
---

# SpecX board

Board opens the task board for this project. It writes no spec, no task, and no code. The board page reloads its data every few seconds while it is open, so it shows live status.

To change priority or order, keep `specx.py board` running. The page then saves each drag or key move to `.specx/tasks.json`. Only a draft task with an approved spec can move to To do from the board.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Stop on any problem and show it. Run `/specx:init` first if `.specx` is missing.
2. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . render`. It copies the board page and writes `.specx/board/tasks.json`.
3. Tell the user to run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . board` in a terminal, then open `http://localhost:8787/` in the browser.
4. Read `.specx/tasks.json`. Show the count of tasks for each status, and the IDs of the tasks in progress and blocked.
5. Tell the user that the page reloads `tasks.json` every few seconds while it is open. Tell the user to reload the page if it shows the message that `tasks.json` could not load.

## Rules for board

- Board never changes a task. Use `/specx:execute` or `specx.py task set` for that.
- The board page is served only by `specx.py board`. It does not open from a file.
