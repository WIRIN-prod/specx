---
name: board
description: Open the SpecX board page in the browser to see the task list, its live status, and move tasks. Use for /specx:board.
---

# SpecX board

Board opens the task board for this project. The page reads and writes `.specx/tasks.json`. It runs no server, so no command has to run first.

## Steps

1. Copy the current page into the project: `mkdir -p .specx/board && cp "${CLAUDE_PLUGIN_ROOT}/board/board.html" .specx/board/board.html`. The copy overwrites the old page, so the board always matches the plugin version.
2. Write `.specx/board/tasks.js` from `.specx/tasks.json`, as rule §5 says. The text is `window.SPECX_TASKS = `, the same JSON, then `;`.
3. Open `.specx/board/board.html` in the user's browser. Nothing else needs to run: no Python, no Node, and no package.
   - Linux: run `xdg-open .specx/board/board.html`.
   - macOS: run `open .specx/board/board.html`.
   - If neither command exists, show the path and tell the user to open it.
4. Tell the user that the page shows the tasks at once. To save a move, click "Open .specx folder" and choose this project's `.specx` folder. The browser asks once for permission to read and write it. The browser must run on the machine that holds the `.specx` folder.
5. Read `.specx/tasks.json`. Show the count of tasks for each status, and the IDs of the tasks in progress and blocked.
6. Tell the user that the page reloads `tasks.js` every 2 seconds. With the folder open, it reads `tasks.json` and writes both files on a move.

## Rules for board

- Board never moves a task by itself. Only the user moves a card in the page. Agents use `/specx:execute`, or edit `.specx/tasks.json` directly.
- Board opens only the copy `.specx/board/board.html`.
- Board never starts a server.
