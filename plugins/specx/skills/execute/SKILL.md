---
name: execute
description: Build every approved SpecX task in parallel waves, each in its own git worktree, with one pull request per task, until nothing is left to build. Use for /specx:execute.
---

# SpecX execute

Execute builds every task of every approved spec. It runs independent tasks in parallel. It stops only when no task is left to build. It never merges. It follows `references/execution-standards.md`, and it gives each executor `references/coding-guide.md`.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`. Stop if it exits with status 1.
   - Read the `executor` line. It is the model for every executor.
2. Read `.specx/RULES.md`. Read each spec with status `approved`, and its parents. Skip a spec that is not approved; show its path.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Stop on any problem and show it.
4. Ask the user for the delivery branch once, if it is not known. It is the base of tasks with no dependency.
5. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . wave`. Read the `ready` list.
   - If `ready` is empty and no task is `in-progress`, go to step 12.
6. For each ready task, mark it in progress: `task set <ID> --status in-progress --agent <name> --branch specx/<ID>`.
7. For each ready task, create its worktree.
   - Base: the delivery branch when the task has no dependency. Otherwise the branch `specx/<dependency-ID>`.
   - If the task has two or more dependencies, run `task set <ID> --status blocked --note "two dependencies"`, and skip it.
   - Run `git worktree add .specx/worktrees/<ID> -b specx/<ID> <base>` from the project root.
   - Run `git check-ignore -q .specx/worktrees`. If it exits with status 1, add `.specx/worktrees/` to `.git/info/exclude`. Do not edit the tracked `.gitignore`.
   - Run `git -C .specx/worktrees/<ID> rev-parse --absolute-git-dir`. Write the task's **Files** list, one path per line, to `specx-scope` in that directory.
8. Start one executor subagent for each ready task in one message, so they run in parallel.
   - Set its model to the `executor` value.
   - Give it its worktree as the working directory.
   - Give it the task steps, its **Files** list, its verification commands, the design subsections it covers, and `references/coding-guide.md`.
   - Tell it to record each assumption with its reason, and to halt at any gap in the spec.
9. When an executor finishes, check its changes. Run `git status --porcelain --untracked-files=all` in its worktree. If a changed path is not in **Files**, run `task set <ID> --status blocked --note "<path> is outside Files"`.
10. Run each verification command. Record its output and exit code. If one fails, send its output to the executor once and run this step again. If it fails again, mark the task `blocked` with the output and do not commit.
11. Commit only the **Files** paths, with the message `<ID>: <title>`. Then run `task set <ID> --status in-review`.
    - Record each executor assumption with `task set <ID> --note "assumption: ..."`.
    - Run the independent check from `/specx:review`. On FAIL, return to step 8 once. On a second FAIL, mark the task `blocked`.
    - Push the branch. Open the pull request with `gh pr create --base <base> --head specx/<ID>`. Store its URL with `task set <ID> --pr <url>`. Do not merge it.
12. Run `wave` again. Repeat steps 5 to 11 until no task is `todo`.
13. Run the milestone review from `/specx:review` for each milestone whose tasks are all `in-review`.
14. Write the final report and show it to the user, then stop. The report lists: pull requests awaiting approval, blocked tasks with reasons, assumptions, open decisions, and milestone review results. It also names what was not checked.
15. When the user says a pull request is merged, run `task set <ID> --status done`. Then run `git worktree remove .specx/worktrees/<ID>`. Do not add `--force`.

## Rules for execute

- Execute never merges a pull request.
- Execute changes only the files a task lists.
- Execute never edits a spec. A gap blocks the task and goes into the report.
- Execute never runs `git push --force`, `git reset --hard`, or deletes a branch it did not create.
