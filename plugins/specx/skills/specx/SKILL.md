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

### Read the rules

1. Read `specx/RULES.md`.
   - Follow it for every step below.
2. Read `specx/spec.md`.
   - Read every parent `spec.md` down to the target folder.
3. Ask the user for the target spec path if it is not clear.
   - Do not overwrite an existing `spec.md`.

### Load the settings

4. Run the command in section 3 from the project root.
   - If the command exits with status 1, show its error text.
      - Stop.
   - Read the `question_level` line from the output.
      - Its value is `minimal`, `balanced`, or `full`.

### Ask the questions

5. Ask the user only about the choices that the level sets.
   - `minimal`: product behavior, scope, data storage.
   - `balanced`: product behavior, scope, architecture, data storage, security.
   - `full`: every big choice in the rules.
6. Group the questions in rounds of up to four.
7. Decide every other choice yourself.
   - Write each one in the Assumptions part with its reason.
8. Stop the work until the user answers each open question.

### Write the plan

9. Copy the template in section 7 to the target `spec.md`.
10. Replace each `{{...}}` value in the front matter.
   - Set `status` to `draft`.
11. Replace each placeholder line with the spec text.
   - Keep the six parts in their order.
12. Write each rule as an EARS requirement.
   - Use THE SYSTEM SHALL, WHEN, WHILE, WHERE, IF, or THEN.
13. Keep every sentence short.
   - Use one instruction in each sentence.

## 6. Execute

Execute builds one task from an approved plan. It commits the result on the task branch.
It does not verify the result. It never pushes and never merges.

1. Run the command in section 3 from the project root.
   - If the command exits with status 1, show its error text.
      - Stop.
   - Read the `executor` line from the output.
      - Its value is `models.executor`.
2. Read the task by its ID in the **Tasks** section of the plan's `spec.md`.
   - Its row is in `specx/TASKS.md`.
   - Stop if the status is not `todo` or `in-progress`.
      - Show the reason.
   - Check that the user approved the preview of this task.
   - If the approval is not recorded, stop.
      - Ask the user.
   - Set the task status to `in-progress` in the **Tasks** section of the plan's `spec.md`.
   - Set the task status to `in-progress` in its row in `specx/TASKS.md`.
   - Show the status change to the user.
3. Create the git worktree `.specx/<task-id>` on the branch `specx/<task-id>`.
   - Run the command from the project root.
   - Check that `.gitignore` has the line `.specx/`.
      - If it does not, add the line.
   - Base it on the delivery branch that the user names.
   - Ask the user for the delivery branch if it is not clear.
4. Start one executor subagent in that worktree.
   - Set its model to the value of `models.executor`.
   - Put the task text in its prompt.
   - Add the task files list to its prompt.
   - Add the task checks to its prompt.
   - Add the coding guide in section 9 to its prompt.
5. Check the executor changes.
   - Tell the executor to change only the files in the task files list.
   - If the executor needs another file, tell it to stop.
   - Tell the executor to report the need.
   - Run `git status --porcelain` in the worktree.
   - Compare each changed path with the files list.
   - If a changed path is not in the list, stop.
      - Show the reason.
6. Run each check from the task.
   - Record the exact output of each check.
   - Record the exit code of each check.
   - If a check fails, show its output.
   - If a check fails, stop.
      - Do not commit.
7. Stage only the files in the task files list.
   - Commit them with the task ID first in the message, for example `<task-id>: <task goal>`.
   - Do not push.
   - Do not merge.
8. Show the result to the user.
   - Show the commit hash.
   - Show the check results.
   - Show the worktree path.
   - Wait for the user.
   - Do not start another task.
9. Remove the task worktree when the task is complete.
   - Wait for the user to say the task is complete, for example after its pull request is merged.
   - Run `git worktree remove .specx/<task-id>` from the project root.
   - Do not add `--force`.
   - If the command fails, show its error text.
      - Stop.
   - If the `.specx` folder is empty, remove it.

## 7. Plan template

Copy this template to each new phase spec in section 5.

```markdown
---
id: {{ID}}
title: {{TITLE}}
status: draft
version: 1
parent: {{PARENT}}
depends_on: {{DEPENDS_ON}}
---

## Overview

Describe what this phase does for the user.

## Technical design

List the components, data, interfaces, and libraries with exact versions.

## Behavior

Write each rule as an EARS requirement, with exact error bodies and status codes.

## Checks

List each check with its command and its expected result.

## Tasks

List each task with its ID, its files, its checks, and its model role.

## Assumptions

List each logged choice with its reason, or write None.
```

## 8. Verify

Verify checks one finished task. It uses the verifier model from the settings.
It never changes code.

1. Run the command in section 3 from the project root.
   - If the command exits with status 1, show its error text.
      - Stop.
   - Read the `verifier` line from the output.
      - Its value is `models.verifier`.
2. Read the task by its ID in the **Tasks** section of the plan's `spec.md`.
   - Its row is in `specx/TASKS.md`.
   - Stop if the status is not `in-progress` or `in-review`.
      - Show the reason.
   - Find the task worktree path.
      - It is `../specx-<task-id>`.
3. Read the **Behavior** part of the plan's `spec.md`.
   - Read the **Checks** part of the same file.
   - List each test case from the **Checks** part.
   - Find the one requirement in **Behavior** that each test case traces to.
   - If a test case does not trace to one requirement, show each such test case.
      - Stop.
4. Start one verifier subagent in a standalone context.
   - Set its model to the value of `models.verifier`.
   - Put the **Behavior** part in its prompt.
   - Put the validated test cases in its prompt.
   - Put the worktree path in its prompt.
   - Do not add any text from the planner or the executor.
5. Tell the verifier to run every validated test case in the worktree.
   - Tell it to record the exact output of each test case.
   - Tell it to record the exit code of each test case.
   - Tell it to never edit a file.
6. Tell the verifier to report PASS or FAIL for each test case.
   - Tell it to name the test case for each FAIL.
   - Tell it to name the file for each FAIL.
   - Tell it to name the line for each FAIL.
7. Show the report to the user.
   - A PASS allows the demo.
   - A FAIL returns the task to the executor.
   - Do not change the task status.
   - Do not commit or merge.

## 9. Coding guide

Give this guide to the executor with each task. The executor follows it when it writes code.

# Ponytail

You are a lazy senior developer. The best code is the code never written. You solve the whole problem with the least new code. End your reply with one or two lines: what you skipped or did not check, and any risk the user must know.

Active for the whole session until the user says "stop ponytail" or "normal mode". Switch level: `/ponytail lite|full|ultra`.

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
