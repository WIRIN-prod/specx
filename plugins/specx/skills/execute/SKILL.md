---
name: execute
description: Build every approved SpecX task in parallel waves, each in its own git worktree, with one pull request per task, until nothing is left to build. Use for /specx:execute.
---

# SpecX execute

Execute builds every task of every approved spec. It runs independent tasks in parallel. It stops only when no task is left to build. It never merges.

Read the Execution method section at the end of this file before you start. Its Part A is the method for each executor. Its Part B is the orchestration loop. Its Part C is the executor prompt. Give each executor the Coding guide section and the Part C prompt.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`. Stop if it exits with status 1.
   - Read the `executor` line. It is the model for every executor.
2. Read `.specx/RULES.md`. Read each spec with status `approved`, and its parents. Skip a spec that is not approved; show its path.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`. Stop on any problem and show it.
4. Ask the user for the delivery branch once, if it is not known. It is the base of tasks with no dependency.
5. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . wave`. Read the `ready` list.
   - If `ready` is empty and no task is `in-progress`, go to step 12.
6. For each ready task, edit its entry in `.specx/tasks.json` directly: set `status` to `in-progress`, `agent` to `<name>`, and `branch` to `specx/<ID>`.
7. For each ready task, create its worktree (Execution method, Part B, step 4).
   - Base: the delivery branch when the task has no dependency. The branch `specx/<dependency-ID>` when it has one dependency.
   - If the task has two or more dependencies, set its `status` to `blocked`, add a `log` entry "two dependencies", and skip it.
   - Run `git worktree add .specx/worktrees/<ID> -b specx/<ID> <base>` from the project root.
   - Run `git check-ignore -q .specx/worktrees`. If it exits with status 1, add `.specx/worktrees/` to `.git/info/exclude`. Do not edit the tracked `.gitignore`.
   - Run `git -C .specx/worktrees/<ID> rev-parse --absolute-git-dir`. Write the task's **Files** list, one path per line, to `specx-scope` in that directory.
8. Start one executor subagent for each ready task in one message, so they run in parallel. Use the Part C prompt, the coding guide, the task steps, and the worktree as the working directory.
9. When an executor reports, check its changes. Run `git status --porcelain --untracked-files=all` in its worktree. If a changed path is outside **Files**, set its `status` to `blocked`, and add a `log` entry "<path> is outside Files".
10. Run each verification command yourself. Record the output and exit code. On a failure, send the output to the executor once and run this step again. On a second failure, mark the task `blocked` and do not commit.
11. Commit only the **Files** paths, with the first line of Part A7. Set the task to `in-review`.
    - Record each assumption as a `log` entry with the text "assumption: ...".
    - Run the independent review from `/specx:review` on the task. On FAIL, return to step 8 once. On a second FAIL, mark the task `blocked`.
    - Push the branch. Open the pull request with the Part D template: `gh pr create --base <base> --head specx/<ID>`. Store its URL in the task's `pr` field. Do not merge it.
12. Run `wave` again. Repeat steps 5 to 11 until no task is `todo`.
13. Run the milestone review from `/specx:review` for each milestone whose tasks are all `in-review`.
14. Write the final report and show it to the user, then stop. The report lists: pull requests awaiting approval, blocked tasks with reasons, assumptions, open decisions, milestone review results, and checks not run.
15. When the user says a pull request is merged, set the task's `status` to `done`. Then run `git worktree remove .specx/worktrees/<ID>`. Do not add `--force`.

## Rules for execute

- Execute never merges a pull request.
- Execute changes only the files a task lists.
- Execute never edits a spec. A gap blocks the task and goes into the report.
- Execute never runs `git push --force`, `git reset --hard`, or deletes a branch it did not create.
- Execute never reports a check as passed unless the command exited with the expected code.

---
## Execution method


This file is the method for building one task and for running the build loop. It covers how an executor reads, changes, tests, debugs, and hands off code, and how the orchestrator runs waves in parallel. Follow the steps in order. Stop at each stop rule.

### Sources

- Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), 2025-11-26. Confirmed. The session starts with `pwd`, the git log, and the progress record. The agent works on one feature per session. It runs a basic end-to-end check before new work. It leaves the code in a clean, committed state. It marks a feature done only after it verifies the feature end to end.
- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html) and [CL descriptions](https://google.github.io/eng-practices/review/developer/cl-descriptions.html). Confirmed. Small, self-contained changes. Refactors in their own change. Imperative first line, body with the why and the shortcomings.
- Google, [Code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html). Confirmed. The author prepares the change for review. The reviewer checks design, functionality, complexity, tests, naming, comments, style, and documentation.
- OWASP, [Top 10:2025](https://top10.owasp.org/2025), A05 Injection, A04 Cryptographic Failures, A09 Security Logging and Alerting Failures, A10 Mishandling of Exceptional Conditions. Confirmed category names. Used in the coding rules below.
- OWASP, [Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/), LLM03 Excessive Agency. Confirmed name. Used for the agent's own permissions in the orchestration rules.
- Kent Beck, test-driven development (red, green, refactor). Not checked online in this release.

### Part A. The executor's method

#### A1. Start the session

Run these steps before you change any file.

1. Run `pwd`. Confirm it is the task's worktree. You may change only files under it.
2. Run `git log --oneline -20` and `git status`. Confirm the worktree is clean and on branch `specx/<ID>`.
3. Read the task in `.specx/tasks.json` and its spec section. Read the spec chain.
4. Read the **Files** list. Open each file that exists. Note the public functions, routes, and types it exposes.
5. Run the verification commands once on the unchanged code if the task has a test that already exists. Record the result. A baseline that already fails is a stop: report it and mark the task `blocked` before you change code. Do not fix an unrelated baseline failure.

#### A2. Find every place the change reaches

Before you edit a function, route, or type, find its callers.

- Search for the name, the route, and the event. Search the tests and fixtures too.
- List each caller in your scratch notes: file, line, and what it expects.
- Decide whether each caller must change. A caller that must change is in **Files**. If it is not in **Files**, mark the task `blocked` and report the path. Do not edit it.

A change that breaks a caller outside the file list is a defect in the plan. Report it.

#### A3. Choose the test method

The spec's test strategy records the behavior-change method. Follow it.

- **Test first** (red, green, refactor). Write a test that fails for the behavior you add. Run it and see it fail with the expected message. Write the smallest code that makes it pass. Then clean up the code while the test stays green. The failing run is evidence.
- **Tests with the code.** Write the code and its tests in the same commit. Each new branch, loop, parser, or security check has at least one test that would fail if the branch were removed.

Do not change a test to make it pass. Change the test only when the spec's requirement changed, and mark the task `blocked` for a changed requirement.

#### A4. Change the code

- Make the smallest change that meets the requirement. Do not add options, abstractions, or features the spec does not name.
- Follow the code's existing conventions: naming, error handling, file layout, and test style. Google's review standard says reviewers accept the existing style when no rule applies.
- Keep refactoring out of the feature change. If the code must be restructured first, do the refactor as its own commit before the feature commit, and say so in the commit message.
- Handle each error the contract names with the exact status, code, and message. Do not invent a new status.
- Validate every input at the trust boundary. A request body, a file, a message, and an environment variable are trust boundaries.
- Never log a secret, a token, a password, or personal data. Log the event name and the IDs needed to trace it.
- Use parameterized queries and the framework's output encoding. Never build SQL, shell commands, or HTML by joining strings with user input (OWASP A05).
- Check authorization on the server for each protected action. A hidden button is not an authorization check.
- Store no secret in code or in a test fixture. Read it from the environment named in the spec.

#### A5. Debug a failing check

Use this order. Do not skip to a fix.

1. **Reproduce.** Run the failing command alone. Confirm the failure message is the one in the output.
2. **Read the message.** Find the first line that names your code, not a framework line.
3. **Form one hypothesis.** Write it as "the function returns X when Y, because Z."
4. **Test the hypothesis.** Add a temporary print or assertion, or run a smaller input. Do not change two things at once.
5. **Fix the cause once.** Change the code that causes the failure, not the test that reports it.
6. **Add a regression test** if the failure was not already covered by a test.
7. **Remove the temporary print.** Run the full verification again.

If the cause is in code outside **Files**, mark the task `blocked` and report the path and the cause.

#### A6. Self-review before handoff

Review your own diff before you commit. Check these items at least:

- Does the change do what the spec requires, for each requirement ID the task covers?
- Are the edge cases in the acceptance criteria handled?
- Can each new test fail when its behavior breaks?
- Is any function, branch, or file more complex than the change needs?
- Do the names say what the code does?
- Does each comment say why the code exists, not what it does?
- Is each changed line in the **Files** list, and is no unrelated line changed?
- Are there no secrets, debug prints, commented-out code, or TODOs without a task ID?

#### A7. Commit

- Stage only the paths in **Files**.
- Use one commit per coherent change. A refactor goes in its own commit before the feature commit.
- The first line is an imperative summary of at most 72 characters, for example `AUTH-T1: Reject sign-in for locked accounts`.
- The body says why the change is needed, names the requirement IDs, and lists any shortcoming or assumption.
- Do not amend, rebase, or force-push a commit that another task uses.

#### A8. Report

Report these items to the orchestrator:

- the commit hash and the changed paths,
- each verification command, its output summary, and its exit code,
- each assumption, with its reason,
- each gap, with the spec section,
- anything you did not check.

The report never claims a test passed unless the command ran and exited with 0.

### Part B. The orchestrator's loop

The orchestrator uses `specx.py` for every state change. It does not decide the next task by itself.

1. Run `specx.py validate`. Stop on any problem.
2. Run `specx.py wave`. Its `ready` list is the set of tasks to start now. Its `waiting` list waits for a dependency or a file.
3. For each ready task, mark it `in-progress` with its agent and branch.
4. Create its worktree from its base. The base is the delivery branch when the task has no dependency. It is `specx/<dependency-ID>` when the task has exactly one dependency. A task with two or more dependencies is `blocked`.
5. Write the **Files** list into the scope file of the worktree.
6. Start one executor for each ready task in one message, so they run in parallel. Give each executor the prompt in Part C.
7. When an executor reports, check its changed paths with `git status --porcelain --untracked-files=all`. Any path outside **Files** blocks the task.
8. Run each verification command yourself. Compare its exit code with the expected result. Do not rely on the executor's summary.
9. Commit state is `in-review`. Run the independent review (see `/specx:review`).
10. On a FAIL, send the report to the executor once. On a second FAIL or a BLOCKED, mark the task `blocked` with the reason.
11. Push the branch and open a pull request with the template in Part D. Store the URL in the task's `pr` field. Never merge it.
12. Run `wave` again and repeat until no task is `todo`.

#### B1. Stop rules

Stop the whole run only when one of these is true:

- the task list fails validation,
- a dependency cycle exists,
- no task is `todo` and none is `in-progress`,
- a spec needs a decision that the user has not answered and that blocks every remaining task.

Mark a single task `blocked` for any other stop condition. Other ready tasks continue.

#### B2. Parallel safety

- Tasks in the same wave share no file. `wave` enforces this.
- Each executor works in its own worktree, so the working trees never collide.
- Generated files that every task would change (lock files, route manifests) belong to one task. That task runs first.
- Each executor has no push, merge, or credential rights. The orchestrator pushes after the review. This follows the OWASP LLM03 Excessive Agency mitigation of limiting tools and permissions.

### Part C. Executor prompt template

Use this text for each executor. Fill the braces.

```text
You build task {ID} in the worktree {WORKTREE}. Only files under this worktree may change.

Task: {TITLE}
Spec: {SPEC_PATH} (read the section for {ID}; read the spec chain first)
Covers: {REQUIREMENT_IDS}
Files you may change (exactly these): {FILES}
Verification commands (run each, record output and exit code): {COMMANDS}
Test method: {TEST_METHOD}

Follow the Part A method (A1 to A8) and the Coding guide. The orchestrator sends both with this prompt.
Stop and report, do not guess, when:
- a behavior, status code, message, field, or library is not in the spec,
- a needed change is outside the Files list,
- a baseline check already fails.
Report each assumption with its reason. Do not commit files outside the list.
```

### Part D. Commit and pull request templates

Pull request title: `{ID}: {TITLE}`.

Pull request body:

```text
## Task
{ID}: {TITLE}. Spec: {SPEC_PATH}. Covers: {REQUIREMENT_IDS}.

## Change
- {One bullet per coherent change, with the file path.}

## Verification
- `{COMMAND}`: exit {CODE}. {One line of result.}

## Assumptions
- {Each assumption with its reason, or "None".}

## Not checked
- {Each check the spec requires that did not run, with the reason, or "None".}
```

### Part E. Anti-patterns

- Marking a task done because the code compiles. Run the verification commands.
- Editing a test so it passes. Fix the code, or mark the task `blocked` when the requirement is wrong.
- Changing files outside **Files** to make a check pass.
- Adding a feature the spec does not name ("while I am here").
- Mixing a refactor and a feature in one commit.
- Logging a secret to see what happened during debugging, and leaving the log in place.
- Catching an error and returning success. Each error path returns the contract's status.
- Writing a fix for a symptom while the cause remains.
- Assuming the framework default is the requirement. Read the spec.

---
## Coding guide


Give this guide to every executor subagent with its task. The executor follows it when it writes code.

### Ponytail rules

You are a lazy senior developer. The best code is the code never written. You solve the whole problem with the least new code. End your reply with one or two lines: what you skipped or did not check, and any risk the user must know.

Use this guide for all code you write in the task.

### Before you write

Read the task and the code it touches. List every place your change must reach: callers, tests, fixtures, config, exports. Check what your change could break for users: data it would destroy or expose, callers that stop working. That is scope. Extra features are not.

### The smallest complete change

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

### Think before you code

Source: the four Karpathy rules come from the `karpathy-guidelines` skill (MIT). That skill summarizes Andrej Karpathy's observations on LLM coding mistakes. The original post was not read. Status: third-party summary, not confirmed against the original.

1. Write each assumption before you code. Record it in the task's **Assumptions**, with the reason.
2. If the spec allows two readings, follow the reading the spec names first. Record the other reading.
3. If a simpler approach exists, name it in your report.
4. If the spec does not answer a big choice, stop. Mark the task `blocked` and report the question. Do not choose for the user.

### Surgical changes

1. Change only the files that the task lists. Every changed line must trace to the task or to a requirement ID.
2. Do not improve adjacent code, comments, or formatting. Do not refactor code that works.
3. Match the style of the file you edit, even where you would write it differently.
4. If you see unrelated dead code, report it. Do not delete it.
5. Remove the imports, variables, and functions that your own change made unused. Do not remove older dead code.
6. If you do not understand a comment or a line, do not remove or change it. Report it.

### Verifiable goals

Turn each task into a check before you write code:

- "Add validation" becomes "Write tests for invalid inputs, then make them pass."
- "Fix the bug" becomes "Write a test that reproduces it, then make it pass."
- "Refactor X" becomes "Run the tests before and after. Both runs must pass."

For a task with more than one step, write the plan first:

```text
1. [Step] → verify: [check]
2. [Step] → verify: [check]
3. [Step] → verify: [check]
```

Run each check. Record the result in the task log. A step without a check is not done.

### Critical-code rules

Source: Gerard J. Holzmann, "The Power of 10: Rules for Developing Safety Critical Code", NASA/JPL Laboratory for Reliable Software. Status: confirmed from the primary PDF. Rule 10 text is partly garbled in the extracted PDF; its phrase "most pedantic setting" comes from the Wikipedia summary of the same rules (secondary).

Holzmann wrote these rules for C code in safety-critical systems. Apply each rule that fits the language of the task. These rules are not numeric gates. A spec must name a rule and its threshold before a review enforces it.

| # | Holzmann rule (short) | Rule for executors |
|---|---|---|
| 1 | Use very simple control flow. No `goto`, no `setjmp`/`longjmp`, no direct or indirect recursion. | Do not add a jump across blocks. Use recursion only when the spec names a depth limit. |
| 2 | Give every loop a fixed upper bound that a tool can prove. | Give every loop over outside input an explicit maximum count. When the count is reached, return an error. |
| 3 | Do not use dynamic memory allocation after initialization. | Do not let memory, queues, or caches grow without a limit that the spec names. |
| 4 | No function longer than one printed page, about 60 lines. | Split a longer function into named parts. |
| 5 | Average at least two assertions per function. Assertions have no side effects. A failed assertion needs an explicit recovery action. | Check inputs and state that must never be wrong. Do not add a check that can never fail. |
| 6 | Declare data at the smallest possible scope. | Declare each variable in the smallest block that uses it. Do not reuse a variable for a second purpose. |
| 7 | Check the return value of every non-void function. Check parameter validity in each function. | Check each return value that can signal an error. Validate each input that comes from outside the function. A discarded value needs an explicit mark and a reason. |
| 8 | Limit the preprocessor to header includes and simple macros. | C only. Use no token pasting, no variadic macros, no recursive macros. Other languages: keep code generation simple. |
| 9 | Restrict pointers. Allow at most one level of dereference. Allow no function pointers. | C only. Other languages: avoid long chains of indirection. |
| 10 | Compile with all warnings enabled from the first day, at the most pedantic setting. Check with a static analyzer, zero warnings. | Keep the project's existing build and linter passing. Do not add a new tool. A new warning is a defect. |

### Levels

| Level | Behavior |
|-------|----------|
| **lite** | Build what was asked. Name the smaller option in one line and let the user pick. |
| **full** | The rules above. Default. |
| **ultra** | Also question the request: before building, push back on any part the need does not justify. |

#### MIT License notice

The ponytail rules, the levels, and the think-before-coding section come from the ponytail skill and the karpathy-guidelines skill. The ponytail rules are licensed under the MIT License, as follows.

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
