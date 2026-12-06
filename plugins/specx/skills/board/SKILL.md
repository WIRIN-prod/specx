---
name: board
description: Build the SpecX task board page from tasks.json and open it in the browser. Use for /specx:board.
---

# SpecX board

Board builds the task board page from `.specx/tasks.json` and opens it. It changes no spec, no task, and no code. The page is read only.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . board`. Stop on any problem and show it. Run `/specx:init` first if `.specx` is missing.
2. Open `.specx/board/board.html` in the user's browser.
   - Linux: run `xdg-open .specx/board/board.html`.
   - macOS: run `open .specx/board/board.html`.
   - If neither command exists, show the path and tell the user to open it.
3. Read `.specx/tasks.json`. Show the count of tasks for each status, and the IDs of the tasks in progress and blocked.
4. Tell the user to run `/specx:board` again after any change to `.specx/tasks.json`. The page does not refresh by itself.

## Rules for board

- Board never changes a task. Use `/specx:execute`, or edit `.specx/tasks.json` directly and then run this skill again.
- The page has no save control. Each build replaces `.specx/board/board.html`.
