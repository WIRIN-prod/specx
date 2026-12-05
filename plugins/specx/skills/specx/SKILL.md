---
name: specx
description: SpecX overview. Explains the .specx folder, the App Router style spec tree, the rules, the task list, and the board. Read this first when the user asks how SpecX works or where its files are.
---

# SpecX

SpecX plans and builds software with AI agents. The user decides. The agent executes. The user watches progress on a board.

## Commands

| Skill | Purpose |
|---|---|
| `/specx:init` | Create `.specx`, save the models and the commit choice, record the phase roadmap, show how to open the board. |
| `/specx:plan` | Write one feature spec, with its tasks, for the user to approve. |
| `/specx:execute` | Build every approved task in parallel waves. Stop when all are built. |
| `/specx:quick` | Take one small feature from spec to pull request in one run. One approval point for the spec. |
| `/specx:board` | Open the task board in the browser, with its live status. |
| `/specx:review` | Check each finished task and each milestone, with tests and security checks. |

## The `.specx` folder

SpecX keeps its record in `.specx/` at the project root. `/specx:init` asks whether git tracks it.

```text
.specx/
  settings.json     models, question level, commit choice
  RULES.md          the rules every skill follows
  spec.md           root spec: product and project-wide decisions
  tasks.json        every task; the board page reads and writes it
  board/board.html  the board page, a copy made by the scaffold; open it in Chrome or Edge
  board/tasks.js    the board data, a copy of tasks.json; the agent writes it after each change
  STATUS.md         where the project stands
  auth/spec.md      one feature folder, one spec.md
  worktrees/        one git worktree per open task (never committed)
```

## Spec tree, like Next.js App Router

- Each feature is a folder. Its `spec.md` is the page of that feature.
- A parent `spec.md` holds **Shared with children**. It applies to every child, as a parent `layout.tsx` wraps its children.
- A folder in parentheses, such as `(admin)`, groups features and adds no level to the tree.
- A folder whose name starts with `_` is not a feature.

## Tools

The skills call one script for every state change. Use it, do not edit `tasks.json` by hand:

```bash
python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . <command>
```

| Command | Use |
|---|---|
| `settings` | Print and check the models and choices. |
| `scaffold` | Create missing `.specx` files from the plugin. Never overwrites. |
| `gitignore --commit yes\|no` | Write the managed `.gitignore` block. |
| `validate` | Check `tasks.json`: IDs, specs, dependencies, cycles, files. |
| `wave` | List the tasks that can be built now. |
| Edit `.specx/tasks.json` | Change a task, set `updated`, and add a `log` entry. No Python runs. |

## Standards

Each skill file holds its whole method. Read the skill you run. It needs no other file for its method.
