---
name: review
description: Check each finished task with a standalone verifier that runs the tests and security checks, and review each milestone before its demo. Use for /specx:review, or when Execute asks for an independent check.
---

# SpecX review

Review checks finished work. It never changes code and never merges. It follows `references/testing-standards.md` and `references/security-standards.md`.

## Task check

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`. Stop if it exits with status 1. Read the `verifier` line.
2. Read the task in `.specx/tasks.json`. Stop unless its status is `in-review`.
3. Read the spec chain. Read the task's **Covers** requirements and the acceptance criteria that cite them.
4. Check the scope. Run `git diff --name-only <base>...specx/<ID>` in the project root. Compare each path with **Files**. A path outside the list is a FAIL.
5. Build the test cases from the task's **Verification** commands, the acceptance criteria, and the security checks the spec names.
   - Stop and report if a covered requirement has no test case.
   - Stop and report if a test case traces to no requirement.
6. Start one verifier subagent in a standalone context.
   - Set its model to the `verifier` value.
   - Give it the covered requirements, the acceptance criteria, the test cases, and the worktree path `.specx/worktrees/<ID>`.
   - Do not give it text from the planner or the executor.
   - Give it no write or edit tools, when the host allows that.
7. Record `git status --porcelain --untracked-files=all` in the worktree. Tell the verifier to run each test case and record its output and exit code. Tell it never to edit a file.
8. Record the same status again. If it changed, mark every test case FAIL and name the changed paths.
9. Give each test case a result from its exit code only. PASS needs exit code 0. Any other code is FAIL. A test that cannot run is BLOCKED with its reason. The verifier's own verdict is a note.
10. Write the report to `.specx/_reviews/<YYYY-MM-DD>-<ID>.md` in ASD-STE100. Name each FAIL with its test case, file, and line.
11. Run `task set <ID> --note "review: <PASS|FAIL|BLOCKED> <report path>"`.
    - PASS: the task may open its pull request.
    - FAIL or BLOCKED: return the result to `/specx:execute`.

## Milestone review

1. Run this review when every task of a milestone is `in-review`.
2. Use the milestone's requirements and the test cases of each task.
3. Run the end-to-end flows from the spec's acceptance criteria in a real browser or client, with the test command in the spec.
4. Write the report to `.specx/_reviews/<YYYY-MM-DD>-<MILESTONE-ID>.md`.
5. If the host has no subagents, state in the report that the review was not independent.

## Rules for review

- Review never changes a file, pushes, or merges.
- Review never sets a task to `done`. The user does that after the merge.
- A security check that the spec requires but that did not run is listed under "not checked".
