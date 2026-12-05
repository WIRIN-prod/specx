---
name: board
description: Open the SpecX board page in the browser to see the task list, its live status, and move tasks. Use for /specx:board.
---

# SpecX board

Board opens the task board for this project. The page reads and writes `.specx/tasks.json`. It runs no server, so no command has to run first.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Stop on any problem and show it. Run `/specx:init` first if `.specx` is missing.
2. Open `${CLAUDE_PLUGIN_ROOT}/board/board.html` in the user's browser.
   - Linux: run `xdg-open` with that path.
   - macOS: run `open` with that path.
   - If neither command exists, show the path and tell the user to open it.
3. Tell the user to click "Open .specx folder" and choose this project's `.specx` folder. The browser asks once. Chrome or Edge can move tasks. Other browsers show the board read only.
4. Read `.specx/tasks.json`. Show the count of tasks for each status, and the IDs of the tasks in progress and blocked.
5. Tell the user that the page reads `tasks.json` every 2 seconds, and that a move in the page writes the file.

## Rules for board

- Board never moves a task by itself. Only the user moves a card in the page. Agents use `/specx:execute`, or edit `.specx/tasks.json` directly.
- Board opens only `board/board.html` in the plugin folder.
- Board never starts a server.
