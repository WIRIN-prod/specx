---
name: review
description: Check each finished task with a standalone verifier that runs the tests, the code review checklist, and the security checks, and review each milestone with end-to-end flows before its demo. Use for /specx:review, or when Execute asks for an independent check.
---

# SpecX review

Review checks finished work. It never changes code, pushes, or merges. Its methods are in `references/code-review.md` (what a reviewer checks), `references/testing-standards.md` (how tests are designed and run), and `references/security-standards.md` (OWASP checks). Its report templates are in `references/templates.md`.

## Task check

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`. Stop if it exits with status 1. Read the `verifier` line.
2. Read the task in `.specx/tasks.json`. Stop unless its status is `in-review`.
3. Read the spec chain, the task's **Covers** requirements, and the acceptance criteria that cite them.
4. Check the scope. Run `git diff --name-only <base>...specx/<ID>` in the project root. A path outside **Files** is a `blocker`.
5. Build the test cases with a technique for each (testing-standards section 2). Include the spec's security checks.
   - Stop and report if a covered requirement has no test case.
   - Stop and report if a test case traces to no requirement.
6. Start one verifier subagent in a standalone context.
   - Set its model to the `verifier` value.
   - Give it the covered requirements, the acceptance criteria, the test cases, the worktree path `.specx/worktrees/<ID>`, and `references/testing-standards.md`.
   - Do not give it text from the planner or the executor.
   - Give it no write or edit tools when the host allows that.
7. Record `git status --porcelain --untracked-files=all` in the worktree. Tell the verifier to run each test case and record its output and exit code. Tell it never to edit a file.
8. Record the same status again. If it changed, mark every test case FAIL and name the changed paths.
9. Run the code review checklist (`references/code-review.md`, part 2) on the diff. Record each finding with its severity: blocker, major, minor, or nit.
10. Run the security checks the spec names (`references/security-standards.md`). Record each row of the table, and list each check that did not run under "Not checked".
11. Give each test case a result from its exit code only. PASS needs the expected exit code. Any other code is FAIL. A test that cannot run is BLOCKED with its reason.
12. Set the result. PASS needs no open `blocker` or `major` finding and no FAIL or BLOCKED test case.
13. Write the report with the task template in `.specx/_reviews/<YYYY-MM-DD>-<ID>.md`, in ASD-STE100.
14. Run `task set <ID> --note "review: <PASS|FAIL|BLOCKED> <report path>"`.
    - PASS: the task may open its pull request.
    - FAIL or BLOCKED: return the result to `/specx:execute`.

## Milestone review

1. Run this review when every task of a milestone is `in-review`.
2. Use the milestone's requirements and the test cases of each task.
3. Run each end-to-end flow from the spec's acceptance criteria in a real browser or client, with the command the spec names. Run one basic flow first. If it fails, report the broken environment and stop.
4. Record what the browser tool could not check, such as a native dialog, under "Not checked".
5. Run the code review checklist on the milestone's full diff, not only on each task.
6. Write the report with the milestone template in `.specx/_reviews/<YYYY-MM-DD>-<MILESTONE-ID>.md`.
7. If the host has no subagents, state in the report that the review was not independent.

## Rules for review

- Review never changes a file, pushes, or merges.
- Review never sets a task to `done`. The user does that after the merge.
- A check that the spec requires and that did not run is listed under "Not checked". It is never reported as passed.
- A reviewer that cannot judge a part (security, concurrency, accessibility) says so and asks for a qualified reviewer.
