# Execution standards

This file is the method for building one task and for running the build loop. It covers how an executor reads, changes, tests, debugs, and hands off code, and how the orchestrator runs waves in parallel. Follow the steps in order. Stop at each stop rule.

## Sources

- Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), 2025-11-26. Confirmed. The session starts with `pwd`, the git log, and the progress record. The agent works on one feature per session. It runs a basic end-to-end check before new work. It leaves the code in a clean, committed state. It marks a feature done only after it verifies the feature end to end.
- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html) and [CL descriptions](https://google.github.io/eng-practices/review/developer/cl-descriptions.html). Confirmed. Small, self-contained changes. Refactors in their own change. Imperative first line, body with the why and the shortcomings.
- Google, [Code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html). Confirmed. The author prepares the change for review. The reviewer checks design, functionality, complexity, tests, naming, comments, style, and documentation.
- OWASP, [Top 10:2025](https://top10.owasp.org/2025), A05 Injection, A04 Cryptographic Failures, A09 Security Logging and Alerting Failures, A10 Mishandling of Exceptional Conditions. Confirmed category names. Used in the coding rules below.
- OWASP, [Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/), LLM03 Excessive Agency. Confirmed name. Used for the agent's own permissions in the orchestration rules.
- Kent Beck, test-driven development (red, green, refactor). Not checked online in this release.

## Part A. The executor's method

### A1. Start the session

Run these steps before you change any file.

1. Run `pwd`. Confirm it is the task's worktree. You may change only files under it.
2. Run `git log --oneline -20` and `git status`. Confirm the worktree is clean and on branch `specx/<ID>`.
3. Read the task in `.specx/tasks.json` and its spec section. Read the spec chain.
4. Read the **Files** list. Open each file that exists. Note the public functions, routes, and types it exposes.
5. Run the verification commands once on the unchanged code if the task has a test that already exists. Record the result. A baseline that already fails is a stop: report it and mark the task `blocked` before you change code. Do not fix an unrelated baseline failure.

### A2. Find every place the change reaches

Before you edit a function, route, or type, find its callers.

- Search for the name, the route, and the event. Search the tests and fixtures too.
- List each caller in your scratch notes: file, line, and what it expects.
- Decide whether each caller must change. A caller that must change is in **Files**. If it is not in **Files**, mark the task `blocked` and report the path. Do not edit it.

A change that breaks a caller outside the file list is a defect in the plan. Report it.

### A3. Choose the test method

The spec's test strategy records the behavior-change method. Follow it.

- **Test first** (red, green, refactor). Write a test that fails for the behavior you add. Run it and see it fail with the expected message. Write the smallest code that makes it pass. Then clean up the code while the test stays green. The failing run is evidence.
- **Tests with the code.** Write the code and its tests in the same commit. Each new branch, loop, parser, or security check has at least one test that would fail if the branch were removed.

Do not change a test to make it pass. Change the test only when the spec's requirement changed, and mark the task `blocked` for a changed requirement.

### A4. Change the code

- Make the smallest change that meets the requirement. Do not add options, abstractions, or features the spec does not name.
- Follow the code's existing conventions: naming, error handling, file layout, and test style. Google's review standard says reviewers accept the existing style when no rule applies.
- Keep refactoring out of the feature change. If the code must be restructured first, do the refactor as its own commit before the feature commit, and say so in the commit message.
- Handle each error the contract names with the exact status, code, and message. Do not invent a new status.
- Validate every input at the trust boundary. A request body, a file, a message, and an environment variable are trust boundaries.
- Never log a secret, a token, a password, or personal data. Log the event name and the IDs needed to trace it.
- Use parameterized queries and the framework's output encoding. Never build SQL, shell commands, or HTML by joining strings with user input (OWASP A05).
- Check authorization on the server for each protected action. A hidden button is not an authorization check.
- Store no secret in code or in a test fixture. Read it from the environment named in the spec.

### A5. Debug a failing check

Use this order. Do not skip to a fix.

1. **Reproduce.** Run the failing command alone. Confirm the failure message is the one in the output.
2. **Read the message.** Find the first line that names your code, not a framework line.
3. **Form one hypothesis.** Write it as "the function returns X when Y, because Z."
4. **Test the hypothesis.** Add a temporary print or assertion, or run a smaller input. Do not change two things at once.
5. **Fix the cause once.** Change the code that causes the failure, not the test that reports it.
6. **Add a regression test** if the failure was not already covered by a test.
7. **Remove the temporary print.** Run the full verification again.

If the cause is in code outside **Files**, mark the task `blocked` and report the path and the cause.

### A6. Self-review before handoff

Review your own diff before you commit. Use the checklist from [code-review.md](../../review/references/code-review.md), part 2, as the reviewer would. Check these items at least:

- Does the change do what the spec requires, for each requirement ID the task covers?
- Are the edge cases in the acceptance criteria handled?
- Can each new test fail when its behavior breaks?
- Is any function, branch, or file more complex than the change needs?
- Do the names say what the code does?
- Does each comment say why the code exists, not what it does?
- Is each changed line in the **Files** list, and is no unrelated line changed?
- Are there no secrets, debug prints, commented-out code, or TODOs without a task ID?

### A7. Commit

- Stage only the paths in **Files**.
- Use one commit per coherent change. A refactor goes in its own commit before the feature commit.
- The first line is an imperative summary of at most 72 characters, for example `AUTH-T1: Reject sign-in for locked accounts`.
- The body says why the change is needed, names the requirement IDs, and lists any shortcoming or assumption.
- Do not amend, rebase, or force-push a commit that another task uses.

### A8. Report

Report these items to the orchestrator:

- the commit hash and the changed paths,
- each verification command, its output summary, and its exit code,
- each assumption, with its reason,
- each gap, with the spec section,
- anything you did not check.

The report never claims a test passed unless the command ran and exited with 0.

## Part B. The orchestrator's loop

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
11. Push the branch and open a pull request with the template in Part D. Store the URL with `task set --pr`. Never merge it.
12. Run `wave` again and repeat until no task is `todo`.

### B1. Stop rules

Stop the whole run only when one of these is true:

- the task list fails validation,
- a dependency cycle exists,
- no task is `todo` and none is `in-progress`,
- a spec needs a decision that the user has not answered and that blocks every remaining task.

Mark a single task `blocked` for any other stop condition. Other ready tasks continue.

### B2. Parallel safety

- Tasks in the same wave share no file. `wave` enforces this.
- Each executor works in its own worktree, so the working trees never collide.
- Generated files that every task would change (lock files, route manifests) belong to one task. That task runs first.
- Each executor has no push, merge, or credential rights. The orchestrator pushes after the review. This follows the OWASP LLM03 Excessive Agency mitigation of limiting tools and permissions.

## Part C. Executor prompt template

Use this text for each executor. Fill the braces.

```text
You build task {ID} in the worktree {WORKTREE}. Only files under this worktree may change.

Task: {TITLE}
Spec: {SPEC_PATH} (read the section for {ID}; read the spec chain first)
Covers: {REQUIREMENT_IDS}
Files you may change (exactly these): {FILES}
Verification commands (run each, record output and exit code): {COMMANDS}
Test method: {TEST_METHOD}

Follow the method in references/execution-standards.md, parts A1 to A8, and the coding guide.
Stop and report, do not guess, when:
- a behavior, status code, message, field, or library is not in the spec,
- a needed change is outside the Files list,
- a baseline check already fails.
Report each assumption with its reason. Do not commit files outside the list.
```

## Part D. Commit and pull request templates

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

## Part E. Anti-patterns

- Marking a task done because the code compiles. Run the verification commands.
- Editing a test so it passes. Fix the code, or mark the task `blocked` when the requirement is wrong.
- Changing files outside **Files** to make a check pass.
- Adding a feature the spec does not name ("while I am here").
- Mixing a refactor and a feature in one commit.
- Logging a secret to see what happened during debugging, and leaving the log in place.
- Catching an error and returning success. Each error path returns the contract's status.
- Writing a fix for a symptom while the cause remains.
- Assuming the framework default is the requirement. Read the spec.
