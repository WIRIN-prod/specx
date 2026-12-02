---
name: verify-v1
description: Check one finished SpecX task with a standalone verifier, using the verifier model set in the project settings. Reports PASS or FAIL. Never edits files and never changes the task status.
---

# SpecX verify (v1)

Verify checks one finished task. It uses the verifier model set in the project settings. It never changes code. Write all text in ASD-STE100.

## Steps

1. Load the settings with `load_settings`. Run this command from the project root:

   ```bash
   python3 -c "import sys; sys.path.insert(0, '${CLAUDE_PLUGIN_ROOT}/scripts'); import settings as s
try: print(s.load_settings('specx/settings.json'))
except s.SettingsError as e: print(e, file=sys.stderr); sys.exit(1)"
   ```

   If the command exits with status 1, show its error text.
   If the command exits with status 1, stop.
   Read the `verifier` value in the output. It is `models.verifier`.

2. Read the task by its ID in the **Tasks** section of the plan's `spec.md`. Its row is in `specx/TASKS.md`. Stop if the status is not `in-progress` or `in-review`. Show the reason.
   - Find the task worktree path. It is `../specx-<task-id>`.

3. Read the **Behavior** and **Checks** parts of the plan's `spec.md`. List each test case from the **Checks** part. Find the one requirement in **Behavior** that each test case traces to. If a test case does not trace to one requirement, show each such test case.
   If a test case does not trace to one requirement, stop.

4. Start one verifier subagent in a standalone context. Set its model to the value of `models.verifier`. Its prompt holds only the **Behavior** part, the validated test cases, and the worktree path. Do not add any text from the planner or the executor.

5. Tell the verifier to run every validated test case in the worktree. Tell it to record the exact output and the exit code of each test case. Tell it to never edit a file.

6. Tell the verifier to report PASS or FAIL for each test case. Tell it to name the test case, the file, and the line of each FAIL.

7. Show the report to the user. A PASS allows the demo. A FAIL returns the task to the executor. Do not change the task status. Do not commit. Do not merge.
