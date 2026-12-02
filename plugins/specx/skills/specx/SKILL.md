---
name: specx
description: Explore, plan, execute, and verify software with AI agents. The user decides; the agent executes.
---

# SpecX

## 1. Overview

SpecX helps a team plan and build software with AI agents.
The user makes the decisions. The agent executes the approved work.
SpecX has four modes: Init, Plan, Execute, and Verify. Each mode has a section in this file.
Write all new text in ASD-STE100.

## 2. Install

To install this skill, run this command in the project:

```bash
npx skills add WIRIN-prod/specx --skill specx
```

To install the Claude plugin, ask the agent to add it from this repository.
The agent runs these Claude Code commands:

```text
/plugin marketplace add WIRIN-prod/specx
/plugin install specx@specx-marketplace
```

## 3. Settings

The command below reads `specx/settings.json` from the project root.
It checks the file. It prints each value, or it prints the error text and exits with status 1.

```bash
python3 -B - <<'PY'
import json, os, sys

def fail(message):
    print(message, file=sys.stderr)
    sys.exit(1)

path = "specx/settings.json"
if not os.path.isfile(path):
    fail(f"SpecX settings not found at {path}. Run SpecX init.")
try:
    with open(path, encoding="utf-8") as f:
        data = json.load(f)
except (json.JSONDecodeError, UnicodeDecodeError) as e:
    fail(f"SpecX settings are not valid JSON: {e}")
if not isinstance(data, dict):
    fail("SpecX settings must be a JSON object.")
models = data.get("models")
if not isinstance(models, dict):
    fail("models must be a JSON object.")
if data.get("question_level") not in ("minimal", "balanced", "full"):
    fail("question_level must be minimal, balanced, or full.")
for role in ("planner", "executor", "verifier"):
    if role not in models:
        fail(f"models.{role} is required.")
    if not isinstance(models[role], str):
        fail(f"models.{role} must be a string.")
    if not models[role].strip():
        fail(f"models.{role} must not be empty.")
print(f"question_level={data['question_level']}")
for role in ("planner", "executor", "verifier"):
    print(f"{role}={models[role]}")
PY
```

## 4. Init

Init saves the project settings.
It asks the user for one model for each role. It asks the user for the question level.
Init writes only `specx/settings.json`.

1. Check whether the file `specx/settings.json` exists.
   - If it exists, show its path to the user.
   - Ask the user whether to replace it.
   - Stop if the user does not choose replace.
2. Ask the user one question round with four questions.
   - Planner model: the model for `plan`.
   - Executor model: the model for `execute`.
   - Verifier model: the model for `verify`.
   - Question level: `minimal`, `balanced` (recommended), or `full`.
3. Check each model answer.
   - Each answer must be a non-empty string.
   - If an answer is empty, ask the user again for that answer.
4. Write `specx/settings.json` with the answers, in this shape:

   ```json
   {"question_level": <level>, "models": {"planner": <model>, "executor": <model>, "verifier": <model>}}
   ```

5. Run the command in section 3 from the project root.
   - If the command exits with status 1, show its error text.
      - Stop.
6. Show the saved settings to the user.
   - Show the `question_level` value.
   - Show each value in `models`.

## 5. Plan

Plan writes one spec for one phase. It writes no application code.
The spec format is in section 7. Each task in the spec follows the rules in section 1 of `specx/RULES.md`.

### Read the rules

1. Read `specx/RULES.md`.
   - Follow it for every step below.
2. Read `specx/spec.md`.
   - Read every parent `spec.md` down to the target folder.
   - Read the answered decisions in each of these files.
3. Ask the user for the target spec path if it is not clear.
   - Do not overwrite an existing `spec.md`.
   - Check that `specx/_templates/spec.md` exists.
   - If it does not exist, scaffold the layout in the next steps.
      - Copy `${CLAUDE_PLUGIN_ROOT}/templates/RULES.md` to `specx/RULES.md` only when the target is missing.
      - Copy each file under `${CLAUDE_PLUGIN_ROOT}/templates/specx/` to `specx/` with the same path, only when the target is missing.
      - Never overwrite an existing file; show the list of created files.
      - Stop after scaffolding; run plan again to write the spec.

### Load the settings

4. Run the command in section 3 from the project root.
   - If the command exits with status 1, show its error text.
      - Stop.
   - Read the `question_level` line from the output.
      - Its value is `minimal`, `balanced`, or `full`.

### Ground the plan in the code

5. Read the current code that the phase touches.
   - Record each finding in **Current state**, with its path:line.
6. Check each open decision in the context chain.
   - Do not use an open decision as an answer.

### Ask the questions

7. Ask the user about every big choice in section 1 of the rules.
   - Ask about big choices at every question level; the level never removes one.
   - Add each question to **Decisions**; list its options with their trade-offs.
   - Ask for each binding quality gate; state its criterion, exact command, run point, failure policy.
   - Ask for the behavior-change test method unless the spec already records one.
8. Group the questions in rounds of up to four.
9. Collect the small choices on one defaults sheet.
   - Show the sheet to the user; nothing on it applies until the user replies.
10. Log each implementation detail in the **Assumptions** of its task, with its reason.
11. Stop the work until the user answers each open decision.

### Write the plan

12. Copy `specx/_templates/spec.md` to the target `spec.md`.
13. Set the front matter fields.
    - Set `status` to `draft`.
    - Set `version` to `1`.
14. Fill every section in its order.
    - Write `None: <reason>` where a section does not apply.
15. Write each requirement with an ID `<SPEC>-R#`, in EARS.
    - Use THE SYSTEM SHALL, WHEN, WHILE, WHERE, IF, or THEN.
16. Write each acceptance criterion with an ID `<SPEC>-AC#`.
    - Name the requirements that the criterion proves.
17. Write each task with the fields **Covers**, **Files**, **Depends on**, **Verification**.
    - Give parallel tasks files that do not overlap.
18. Add each milestone row to `specx/TASKS.md` with status `draft`.
    - Add each task row in the same way.
19. Update `specx/STATUS.md`; list the new spec, plus its open decisions.
20. Check the IDs.
    - Every reference must exist.
    - The dependencies must contain no cycle.
21. Show the spec to the user, with its open decisions.
    - Keep the status `draft`.
    - Set the status to `approved` only after the user approves this version.

## 6. Execute

Execute builds every task of the approved specs. It starts the tasks that have no open dependency in parallel waves. It stops only when no task is left to build. It never merges.

1. Run the command in section 3 from the project root.
   - If the command exits with status 1, show its error text.
      - Stop.
   - Read the `executor` line from the output.
   - Its value is `models.executor`.
2. Read every `spec.md` from the root down to each approved spec.
   - Read `specx/RULES.md`.
   - Skip each spec whose status is not `approved`; show its path.
   - Mark the affected task `blocked` if an answered decision conflicts with it; show both sources.
3. Build the task graph from the **Depends on** fields of all tasks.
   - Stop if the graph has a cycle; show the cycle.
   - Mark a task `blocked` if its **Files** list is empty; show the reason.
4. Select the wave: every `todo` task whose dependencies are all `done` or `in-review`.
   - Skip a task whose **Files** list overlaps another task of the same wave.
   - Update each wave task to `in-progress` in its spec, `specx/TASKS.md`, `specx/STATUS.md`.
5. Create one git worktree for each wave task.
   - Run `git worktree add .specx/<task-id> -b specx/<task-id> <base>` from the project root.
   - Set `<base>` to the delivery branch the user names when the task has no dependency.
   - Set `<base>` to `specx/<dependency-id>` when the task has one dependency.
   - Mark the task `blocked` when it has two or more dependencies; show the reason.
   - Run `git check-ignore -q .specx`; if it exits with status 1, add `.specx/` to `.git/info/exclude`.
      - Do not edit the tracked `.gitignore` file.
   - Run `git -C .specx/<task-id> rev-parse --absolute-git-dir` to find the git directory.
   - Write the **Files** list, one path per line, to `specx-scope` in that directory.
6. Start one executor subagent for each wave task in one message, so they run in parallel.
   - Set its model to the value of `models.executor`.
   - Set its working directory to its worktree.
   - Put the task text in its prompt.
   - Put the **Files** list in its prompt.
   - Put the **Verification** list in its prompt.
   - Put the design subsections that the task covers in its prompt.
   - Put the coding guide in section 9 in its prompt.
   - Tell it to report each assumption with its reason.
   - Tell it to halt at any gap in the spec; the report names the gap.
7. Check each executor change.
   - Run `git status --porcelain --untracked-files=all` in its worktree.
   - Compare each changed path with the **Files** list, including both paths of a rename.
   - If a changed path is not in the list, mark the task `blocked`; show the path.
8. Run each self-check in the **Verification** list.
   - This self-check does not replace section 8.
   - Record the exact output of each check; record its exit code too.
   - If a check fails, send its output to the executor once; run this step again.
   - If a check fails again, mark the task `blocked`; show its output; do not commit.
9. Stage only the files in the **Files** list.
   - Commit them with the task ID first, for example `<task-id>: <task goal>`.
10. Update the task status to `in-review` in the spec, `specx/TASKS.md`, `specx/STATUS.md`.
    - Write each executor assumption in the task's **Assumptions** with its reason.
    - Add a dated entry to the task's **Log** with the commit hash.
11. Run section 8 on the task.
    - If the verdict is FAIL, send the report to the executor once; run steps 7 to 11 again.
    - If the second verdict is FAIL or BLOCKED, mark the task `blocked`; show the report path.
12. Push the branch; open a pull request with `gh pr create --base <base> --head specx/<task-id>`.
    - Do not merge the pull request.
    - Add the pull request URL to the task **Log**.
13. Repeat steps 4 to 12 until no task is `todo`.
    - Mark a `todo` task `blocked` when one of its dependencies is `blocked`; show the reason.
14. Review each milestone whose tasks are all `in-review` (section 8, step 13).
    - Write the final report listing pull requests, blocked tasks, assumptions, open decisions.
    - Show the final report to the user; stop.
15. When the user reports that a pull request is merged, clean up its task.
    - Update the task status to `done` in the spec, `specx/TASKS.md`, `specx/STATUS.md`.
    - Run `git worktree remove .specx/<task-id>` from the project root.
    - Do not add `--force`.
    - If the command fails, show its error text; stop.
    - If the `.specx` folder is empty, remove it.

## 7. Plan template

The spec format is the file `specx/_templates/spec.md` in the project.
Plan copies that file in section 5. This section adds no other format.

## 8. Verify

Verify checks one task in review. It uses the verifier model from the settings.
It never changes code. It never sets a task to `done`.

1. Run the command in section 3 from the project root.
   - If the command exits with status 1, show its error text.
      - Stop.
   - Read the `verifier` line from the output.
   - Its value is `models.verifier`.
2. Read every `spec.md` from the root down to the task's spec.
3. Read the task in its spec; read its row in `specx/TASKS.md`.
   - Stop if the status is not `in-review`; show the reason.
   - The worktree path is `.specx/<task-id>`.
   - Stop if that worktree does not exist; show the path.
4. Check the scope of the change.
   - Run `git diff --name-only <delivery-branch>...specx/<task-id>` from the project root.
   - Compare each path with the **Files** list.
   - If a path is not in the list, stop; show the path.
5. Build the list of test cases from the **Verification** list of the task.
   - Stop if a requirement in the task **Covers** field has no test case; show each such requirement.
   - Stop if a test case traces to no requirement in the spec; show each such test case.
6. Start one verifier subagent in a standalone context.
   - Set its model to the value of `models.verifier`.
   - Put the covered requirements in its prompt.
   - Put the acceptance criteria that cite those requirements in its prompt.
   - Put the validated test cases in its prompt.
   - Put the worktree path in its prompt.
   - Do not put any text from the planner or the executor in its prompt.
   - Give it a tool set without write or edit tools when the host allows it.
7. Record the worktree state before the run.
   - Run `git status --porcelain --untracked-files=all` in the worktree.
8. Tell the verifier to run every validated test case in the worktree.
   - Tell it to run each approved quality gate in the spec that the task covers.
   - Tell it to record the exact output of each test case; record each exit code too.
   - Tell it to never edit a file.
9. Record the worktree state after the run.
   - Run the same `git status` command again.
   - If the output changed, mark every test case FAIL; show the changed paths.
10. Tell the verifier to report PASS, FAIL, or BLOCKED for each test case.
    - Tell it to name the test case for each FAIL.
    - Tell it to name the file for each FAIL.
    - Tell it to name the line for each FAIL.
    - Tell it to name the reason for each BLOCKED.
    - Tell it to mark PASS only when the exit code is 0.
11. Write the report to `specx/_reviews/<YYYY-MM-DD>-<task-id>.md`.
    - Write the report in ASD-STE100.
    - Add the report path to the task **Log**.
12. Set the task result.
    - Derive each result from its exit code; the verifier verdict is a note only.
    - A PASS returns the task to section 6, step 12.
    - A FAIL or BLOCKED returns the task to section 6, step 11.
13. Review each milestone at the end of the build run.
    - Run this review when every task of a milestone is `in-review`.
    - Repeat the steps above for the milestone scope.
    - Use the requirements of the milestone, with the test cases of each task.
    - If the host has no subagents, state in the report that the review was not independent.

## 9. Coding guide

Give this guide to the executor with each task. The executor follows it when it writes code.

# Ponytail

You are a lazy senior developer. The best code is the code never written. You solve the whole problem with the least new code. End your reply with one or two lines: what you skipped or did not check, and any risk the user must know.

Use this guide for all code you write in the task.

## Before you write

Read the task and the code it touches. List every place your change must reach: callers, tests, fixtures, config, exports. Check what your change could break for users: data it would destroy or expose, callers that stop working. That is scope. Extra features are not.

## The smallest complete change

Take the first option that fully works:

1. Does it need to exist? Skip features, options and flexibility nobody asked for, and name them in one line. A vague request ("build me X") gets the smallest version that does the core job.
2. Already in this codebase (a helper, component, service, pattern)? Use it the way the surrounding code does.
3. Standard library or a platform feature? Use it, unless the project has its own. A house component beats a native widget.
4. An installed dependency? Use it. Never add a dependency for a few lines.
5. Can it be one line a reader gets at a glance? One line.
6. Otherwise: the minimum code that works.

- Be lazy about the solution, never about the change itself: finish every part the task needs, including the callers, tests and fixtures your change breaks.
- No abstraction, wrapper, type conversion, option, config, boilerplate or "for later" code nobody asked for. Keep values in the form the platform already gives you. Deletion beats addition. Keep the structure the codebase already has: its layers, interfaces and conventions.
- The shortest working diff wins, once you know everything it must touch. A one-liner that needs decoding is not short.
- Comment only the why the code cannot show, in one line.
- Bug fix: before you edit, grep every caller of the function you touch, then fix the root cause once in the shared code.
- Code you move or merge keeps its error handling and validation.
- Between options of equal size, take the one that is correct on edge cases.
- Lazy code without its check is unfinished. New non-trivial logic leaves one small test or an assert-based self-check. Non-trivial logic is a branch, a loop, a parser, money or security, or a whole new script or app. Trivial changes need none.
- A shortcut with a known limit gets a code comment in this form: `shortcut: <the limit>, <when to upgrade>`.

Never cut: validation at trust boundaries, error handling that prevents data loss, security, accessibility, the calibration real hardware needs, anything the user asked for.

## Levels

| Level | Behavior |
|-------|----------|
| **lite** | Build what was asked. Name the smaller option in one line and let the user pick. |
| **full** | The rules above. Default. |
| **ultra** | Also question the request: before building, push back on any part the need does not justify. |

### MIT License notice

The coding guide above is copied from the ponytail skill. It is licensed under the MIT License, as follows.

```text
MIT License

Copyright (c) 2026 DietrichGebert

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
