# SpecX

SpecX is a Claude Code plugin. You decide. Agents execute.

## Commands

| Command | What it does |
|---|---|
| `/specx:init` | Sets the model for each role and the question level. Saves them in `specx/settings.json`. |
| `/specx:plan` | Writes one build-ready spec and its tasks for one phase. It writes no application code. |
| `/specx:execute` | Builds one approved task in its own git worktree, using the executor model. |
| `/specx:verify` | Checks one finished task with a standalone verifier. It reports PASS or FAIL. |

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

1. Run `/specx:init` in your project.
2. Run `/specx:plan` to write the spec for the next phase.
3. Approve the spec.
4. Run `/specx:execute` to build the first task.
5. Run `/specx:verify` to check the task.

## Migrating from version 0.x

Projects made with version 0.x use the old commands. Run `/specx:init`. Then run `/specx:plan`.
