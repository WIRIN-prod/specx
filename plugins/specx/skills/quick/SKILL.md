---
name: quick
description: Take one small feature from idea to pull request in one run. Writes one spec, waits for one approval, builds it, verifies it, and opens one pull request. Use for /specx:quick. For larger features, use /specx:plan.
---

# SpecX quick

Quick handles one small feature in one run. It replaces the separate plan, execute, and review steps for that feature. It keeps one approval point: the user approves the spec before any code is written. The user still approves the pull request before any merge.

## Steps

1. Read `.specx/RULES.md`. If it is missing, run `/specx:init` first and stop. Read `.specx/spec.md`, and every parent spec of the feature. A feature is small when one spec and one task cover it, with no new dependency, no new data store, and no change to an approved interface. If the feature is larger, stop and tell the user to run `/specx:plan`.
2. If a big choice is needed, stop. Add it as an open decision to the spec of the feature, with the options and their trade-offs. Ask the user. Do not choose. Big choices are listed in rule 1 of `.specx/RULES.md`.
3. Write `.specx/<feature>/spec.md` in the format of `.specx/_templates/spec.md`, with status `draft`. Write one task in `.specx/tasks.json` for it, with its ID in the spec. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Show the spec and the task to the user.
4. Wait for the user's reply. Build nothing until the user replies with approval of this exact spec version. If the reply asks for a change, change the draft and show it again.
5. On approval, set the spec status to `approved`, bump its version, and add a change-log row with the date and the user's words. Set the task's `status` to `todo` in `.specx/tasks.json`.
6. Create a git worktree for the task at `.specx/worktrees/<TASK-ID>` on branch `specx/<TASK-ID>`. Write the tests first (rule 10 of `.specx/RULES.md`). Confirm each test fails. Then write the code that makes them pass. Run the commands named in the spec. Record each result.
7. Bump the `version` in the plugin manifest of this repository, as `CLAUDE.md` requires for every change.
8. Verify the task. Check each requirement against its test. Run the security checks the spec names. If a subagent is available, give the check to a subagent that did not write the code. If none is available, say in the report that the review was not independent.
9. Commit the work with the task ID in the message. Push the branch. Open one pull request with the spec, the tests, the commands run, and the results. Set the task's `status` to `in-review` and its `pr` to the URL in `.specx/tasks.json`. Update `.specx/STATUS.md`.
10. Stop. Do not merge. Show the user the pull request URL, the commands run and their results, every assumption, and what was not checked.

## Rules for quick

- Quick never skips the spec approval in step 4.
- Quick never merges. Only the user approves a merge.
- Quick changes a task only in `.specx/tasks.json`, and only as steps 5 and 9 say.
- Quick writes every choice that is not an implementation detail as an open decision, and stops.
- Quick reports every assumption in the final message, with its reason.
