# SpecX

SpecX is a Claude Code plugin. You decide. Agents execute.

## Skills

| Skill | What it does |
|---|---|
| `/specx:init` | Creates `.specx/`. Saves the models, the question level, and whether git tracks `.specx`. Writes the board. |
| `/specx:plan` | Writes one feature spec and its tasks for one phase. Writes no application code. |
| `/specx:execute` | Builds every approved task in parallel waves, one git worktree and one pull request per task. Stops when nothing is left to build. |
| `/specx:quick` | Takes one small feature from spec to pull request in one run. Asks for one approval of the spec first. |
| `/specx:board` | Rebuilds the board and opens it in the browser. It shows the live task list and each task's status. |
| `/specx:review` | Checks each finished task with a standalone verifier, and reviews each milestone with end-to-end and security checks. |

## The board

`/specx:init` and every build write `.specx/board/index.html`. Open it in a browser. It is one page with the tasks inside it. It shows each status column, its priority bands (urgent, high, medium, low), which agent works on which task, its branch, and its pull request. It makes no network request. To change a task, use `specx.py task set`, then run `specx.py render` or `/specx:board` again.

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

1. Run `/specx:init` in your project. Answer the questions. Open `.specx/board/index.html` in a browser.
2. Run `/specx:plan` to write the spec for a feature. Approve the spec.
3. Run `/specx:execute`. It builds all approved tasks and stops when nothing is left.
4. Review the pull requests and merge the ones you approve.
5. Run `/specx:review` to check the milestones before the demo.

## Migrating from version 1.x

Version 2.0 moves the record from `specx/` to `.specx/` and replaces `specx/TASKS.md` with `.specx/tasks.json`. Commands are now skills. Move the folder with `git mv specx .specx`, then run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Projects on 0.x must run `/specx:init` first.
