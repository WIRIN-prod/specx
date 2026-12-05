# SpecX

SpecX is a Claude Code plugin. You decide. Agents execute.

## Skills

| Skill | What it does |
|---|---|
| `/specx:init` | Creates `.specx/`. Saves the models, the question level, and whether git tracks `.specx`. Shows how to open the board. |
| `/specx:plan` | Writes one feature spec and its tasks for one phase. Writes no application code. |
| `/specx:execute` | Builds every approved task in parallel waves, one git worktree and one pull request per task. Stops when nothing is left to build. |
| `/specx:quick` | Takes one small feature from spec to pull request in one run. Asks for one approval of the spec first. |
| `/specx:board` | Opens the board page in the browser. It shows the live task list, each task's status, and lets you move tasks. |
| `/specx:review` | Checks each finished task with a standalone verifier, and reviews each milestone with end-to-end and security checks. |

## The board

The board is one HTML page, `.specx/board/board.html`, with its data in `.specx/board/tasks.js`. The scaffold copies the page from the plugin, and `/specx:board` refreshes the copy. The page shows the data at once, with no prompt. It has no server and no build step. Open it in Chrome or Edge, choose the `.specx` folder once, and the page reads and writes `.specx/tasks.json`. It shows each status column, its priority bands (urgent, high, medium, low), which agent works on which task, its branch, and its pull request. It reads the file every 2 seconds, so changes by agents show up live. It makes no network request. Firefox and Safari show the board read only. Drag a card to change its priority or order, and drag a draft task into To do once its spec is approved.

## Where SpecX keeps its files

```text
.specx/
  settings.json   models and choices
  RULES.md        the rules
  spec.md         the root spec; each feature folder has its own spec.md
  tasks.json      every task; the board page reads and writes it
  board/board.html  the board page
  board/tasks.js    the board data, a copy of tasks.json
  worktrees/      open task worktrees (never committed)
```

Each feature is a folder, like a Next.js App Router page. Its `spec.md` holds the plan for that feature.

## Requirements

To view and move tasks on the board, you need only a browser. Use Chrome or Edge to save. The board page is `.specx/board/board.html`. It needs no packages, no Node, and no Python.

To run the SpecX commands (`/specx:init`, `/specx:plan`, `/specx:execute`), you need:

- Python 3, available as `python3`.
- GitHub CLI (`gh`), installed and signed in.
- A git remote for the project.

## Install

To install the skill, run this command in your project:

```bash
npx skills add WIRIN-prod/specx --skill specx
```

To install the plugin, run these commands in Claude Code:

```text
/plugin marketplace add WIRIN-prod/specx
/plugin install specx@specx-marketplace
```

## Start

1. Run `/specx:init` in your project. Answer the questions. Open the board page `.specx/board/board.html` in Chrome or Edge.
2. Run `/specx:plan` to write the spec for a feature. Approve the spec.
3. Run `/specx:execute`. It builds all approved tasks and stops when nothing is left.
4. Review the pull requests and merge the ones you approve.
5. Run `/specx:review` to check the milestones before the demo.

## Migrating from version 1.x

Version 2.0 moves the record from `specx/` to `.specx/` and replaces `specx/TASKS.md` with `.specx/tasks.json`. Commands are now skills. Move the folder with `git mv specx .specx`, then run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Projects on 0.x must run `/specx:init` first.
