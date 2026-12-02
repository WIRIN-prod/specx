---
name: execute-v1
description: Build one task from an approved SpecX plan in its own git worktree, using the executor model set in the project settings. Commits the result on the task branch. Never pushes and never merges.
---

# SpecX execute (v1)

Execute builds one task from an approved plan. It commits the result on the task branch. It does not verify the result. It never pushes and never merges. Write all text in ASD-STE100.

## Steps

1. Load the settings with `load_settings`. Run this command from the project root:

   ```bash
   python3 -c "import sys; sys.path.insert(0, '${CLAUDE_PLUGIN_ROOT}/scripts'); import settings as s
try: print(s.load_settings('specx/settings.json'))
except s.SettingsError as e: print(e, file=sys.stderr); sys.exit(1)"
   ```

   If the command exits with status 1, show its error text. Stop.
   Read the `executor` value in the output. It is `models.executor`.

2. Read the task by its ID in the **Tasks** section of the plan's `spec.md`. Its row is in `specx/TASKS.md`. Stop if the status is not `todo` or `in-progress`. Show the reason.
   - Check that the user approved the preview of this task. If the approval is not recorded, stop. Ask the user.
   - Set the task status to `in-progress` in the **Tasks** section of the plan's `spec.md`.
   - Set the task status to `in-progress` in its row in `specx/TASKS.md`.
   - Show the status change to the user.

3. Create the git worktree `../specx-<task-id>` on the branch `specx/<task-id>`. Base it on the delivery branch that the user names. Ask the user for the delivery branch if it is not clear.

4. Start one executor subagent in that worktree. Set its model to the value of `models.executor`. Its prompt holds the task text. Add the task's files list and checks to the prompt. Add the coding guide `${CLAUDE_PLUGIN_ROOT}/guides/coding.md` to the prompt.

5. Tell the executor to change only the files in the task's files list. If the executor needs another file, tell it to stop. Tell it to report the need. Run `git status --porcelain`. Compare each changed path with the files list. If a changed path is not in the list, stop. Show the reason.

6. Run each check from the task. Record the exact output of each check. Record the exit code of each check. If a check fails, show its output. Stop. Do not commit.

7. Stage only the files in the task's files list. Commit them with the task ID first in the message, for example `<task-id>: <task goal>`. Do not push. Do not merge.

8. Show the commit hash, the check results, and the worktree path to the user. Then wait for the user. Do not start another task.
