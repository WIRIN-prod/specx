# SpecX

SpecX is a Claude Code plugin. You decide. Agents execute.

## Skills

| Skill | What it does |
|---|---|
| `/specx:init` | Creates `.specx/`. Saves the models, the question level, and whether git tracks `.specx`. Writes the board. |
| `/specx:plan` | Writes one feature spec and its tasks for one phase. Writes no application code. |
| `/specx:execute` | Builds every approved task in parallel waves, one git worktree and one pull request per task. Stops when nothing is left to build. |
| `/specx:board` | Rebuilds the board and opens it in the browser. It shows the live task list and each task's status. |
| `/specx:review` | Checks each finished task with a standalone verifier, and reviews each milestone with end-to-end and security checks. |

## The board

`/specx:init` and every build write the board page `.specx/board/index.html` and the task data `.specx/board/tasks.json`. The page shows each task in its status column, which agent works on which task, its branch, and its pull request. It reads `tasks.json` every 3 seconds. Open it through the server, not from a file.

Each status column has four priority bands: urgent, high, medium, and low. To change the order of work, run `python3 plugins/specx/scripts/specx.py --root . board` in a terminal, then open `http://localhost:8787/`:

- Drag a card within a column to change its rank. Drag it to another band to change its priority.
- Focus a card and press Alt+Up or Alt+Down to move it one place in its band. Press Alt+Left or Alt+Right to move it to the band above or below.
- Drag a draft task with an approved spec into To do to queue it. Its priority is kept, and it goes to the end of the To do band.

The server listens on `127.0.0.1` only. A page opened from a file cannot read the tasks. It shows a message instead.

## Where SpecX keeps its files

```text
.specx/
  settings.json   models and choices
  RULES.md        the rules
  spec.md         the root spec; each feature folder has its own spec.md
  tasks.json      every task
  board/          the board (generated, not committed)
  worktrees/      open task worktrees (never committed)
```

Each feature is a folder, like a Next.js App Router page. Its `spec.md` holds the plan for that feature.

## Requirements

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

1. Run `/specx:init` in your project. Answer the questions. Run `specx.py board` and open `http://localhost:8787/`.
2. Run `/specx:plan` to write the spec for a feature. Approve the spec.
3. Run `/specx:execute`. It builds all approved tasks and stops when nothing is left.
4. Review the pull requests and merge the ones you approve.
5. Run `/specx:review` to check the milestones before the demo.

## Migrating from version 1.x

Version 2.0 moves the record from `specx/` to `.specx/` and replaces `specx/TASKS.md` with `.specx/tasks.json`. Commands are now skills. Move the folder with `git mv specx .specx`, then run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Projects on 0.x must run `/specx:init` first.
