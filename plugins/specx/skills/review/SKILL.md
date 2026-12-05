---
name: review
description: Check each finished task with a standalone verifier that runs the tests, the code review checklist, and the security checks, and review each milestone with end-to-end flows before its demo. Use for /specx:review, or when Execute asks for an independent check.
---

# SpecX review

Review checks finished work. It never changes code, pushes, or merges. Its methods are the sections at the end of this file: Code review standard, Testing standards, Security standards, and Report templates.

## Task check

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`. Stop if it exits with status 1. Read the `verifier` line.
2. Read the task in `.specx/tasks.json`. Stop unless its status is `in-review`.
3. Read the spec chain, the task's **Covers** requirements, and the acceptance criteria that cite them.
4. Check the scope. Run `git diff --name-only <base>...specx/<ID>` in the project root. A path outside **Files** is a `blocker`.
5. Build the test cases with a technique for each (Testing standards, section 2). Include the spec's security checks.
   - Stop and report if a covered requirement has no test case.
   - Stop and report if a test case traces to no requirement.
6. Start one verifier subagent in a standalone context.
   - Set its model to the `verifier` value.
   - Give it the covered requirements, the acceptance criteria, the test cases, the worktree path `.specx/worktrees/<ID>`, and the Testing standards section only.
   - Do not give it text from the planner or the executor.
   - Give it no write or edit tools when the host allows that.
7. Record `git status --porcelain --untracked-files=all` in the worktree. Tell the verifier to run each test case and record its output and exit code. Tell it never to edit a file.
8. Record the same status again. If it changed, mark every test case FAIL and name the changed paths.
9. Run the code review checklist (Code review standard, Part 2) on the diff. Record each finding with its severity: blocker, major, minor, or nit.
10. Run the security checks the spec names (Security standards). Record each row of the table, and list each check that did not run under "Not checked".
11. Give each test case a result from its exit code only. PASS needs the expected exit code. Any other code is FAIL. A test that cannot run is BLOCKED with its reason.
12. Set the result. PASS needs no open `blocker` or `major` finding and no FAIL or BLOCKED test case.
13. Write the report with the task template in `.specx/_reviews/<YYYY-MM-DD>-<ID>.md`, in ASD-STE100.
14. Add a `log` entry to the task in `.specx/tasks.json` with the text "review: <PASS|FAIL|BLOCKED> <report path>".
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

---
## Code review standard


This file is the method for the reviewer. The reviewer is a separate agent with no write rights. It reads each changed line and its context, and it reports findings with a severity. The method follows Google's engineering practices for code review.

### Sources

- Google, [Code review standard](https://google.github.io/eng-practices/review/reviewer/standard.html). Confirmed. Key rule, quoted: "In general, reviewers should favor approving a CL once it is in a state where it definitely improves the overall code health". Also: "Technical facts and data overrule opinions and personal preferences." Also: "Nit:" prefixes mark optional points.
- Google, [What to look for in a code review](https://google.github.io/eng-practices/review/reviewer/looking-for.html). Confirmed. Key questions: "Does this CL do what the developer intended?", "Is the CL more complex than it should be?", "Did the developer pick good names for everything?", "Usually comments are useful when they explain why some code exists, and should not be explaining what some code is doing.", "If documentation is missing, ask for it."
- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html). Confirmed. About 100 lines is usually reasonable. About 1000 lines is usually too large. The size judgment belongs to the reviewer.
- Holzmann, G. J., "The Power of 10: Rules for Developing Safety Critical Code", NASA/JPL. Confirmed from the primary PDF. The rules are for C code. Their checks are in items 2.2, 2.3, 2.4, and 2.7 below. Each check applies only when the spec names it or the project already enforces it.
- Karpathy's four coding rules, as summarized in the `karpathy-guidelines` skill (MIT). Third-party summary; the original post was not read. Checks are in items 2.4, 2.11, and 2.12 below.

### Part 1. The standard

1. The primary goal of review is to keep the codebase's health from declining and to improve it over time.
2. Approve a change when it definitely improves code health. Perfection is not required.
3. Do not block a change for a point that is a matter of taste. Mark such a point `nit`.
4. Do not approve a change that makes code health worse. The only exception is an emergency that the spec names.
5. Technical facts and measurements decide a disagreement. Opinions do not.
6. The style guide is the authority for style. Where no guide exists, match the surrounding code.
7. When two designs are both valid, accept the author's choice. Otherwise, decide by standard design principles.
8. When a disagreement cannot be settled from the rules, record both positions and ask the user. Do not stall the run.

### Part 2. The checklist

Work through each item for every changed file. Record a finding only when the item fails or a reviewer would need the answer.

#### 2.1 Design

- Does the change fit the codebase? Does it belong in this module, or in a library?
- Do the new interactions between components make sense?
- Is the change consistent with the contracts in the spec (Interfaces section)?
- Does the change add a dependency that the spec does not name? If yes, it is a `blocker`.

#### 2.2 Functionality

- Does the change do what the spec requires, for each requirement ID the task covers?
- Trace each acceptance criterion through the code. Name the line that implements each one.
- Check edge cases: empty input, the boundary values in the spec, the maximum size, and the duplicate.
- Check each error path returns the status, code, and message the spec names.
- Check concurrency: two requests on the same row, a retry after a timeout, and a shared cache. Name the locking or idempotency mechanism. A missing mechanism is a `major` finding.
- Check user-facing behavior: the text, the state after each action, and the behavior on failure.
- Does each loop over outside input stop? Name its upper bound. A loop with no bound is a `major` finding.
- Does the code check each return value that can signal an error? A missing check is a `major` finding.
- Does the code check each input that comes from outside the function? A missing check is a `major` finding.

#### 2.3 Complexity

- Can a reader understand each function quickly?
- Is there a branch, abstraction, option, or extension point that no requirement uses? Report it as `minor` with the reason: speculative code.
- Is a function longer than its job requires? Name the part that can move out.
- If the spec names a function length limit, a longer function is a finding at the severity the spec gives. If the spec names no limit, a long function is a `nit`. Do not invent a limit.
- Is there a `goto`, a jump across blocks, or recursion? A jump is a `major` finding. Recursion without a depth limit is a `minor` finding.
- Is each variable declared in the smallest scope that uses it? A wider scope is a `nit`.

#### 2.4 Tests

- Are tests included for the change? Each new behavior needs one test. Missing tests are a `major` finding.
- Would each test fail if its behavior broke? Name the mutation you would apply to check it.
- Are the assertions specific? An assertion that checks only that a value exists is a weak assertion.
- Does a test depend on another test, on the time of day, or on test order? Report it as `major`.
- Is each bug fix backed by a test that fails before the fix and passes after it? A missing test is a `major` finding.
- Do the checks in the code have no side effects? A check that changes state is a `major` finding.
- Does each test trace to a requirement ID? A test without an ID is `minor`.

#### 2.5 Naming

- Does each name say what the thing is or does?
- Is each name short enough to read in the context where it is used?

#### 2.6 Comments

- Does each comment explain why the code exists? A comment that repeats the code is `nit`.
- Is each TODO tied to a task ID? A TODO without one is `minor`.
- Is commented-out code present? It is `minor`. Ask for removal.

#### 2.7 Style and consistency

- Does the code follow the style guide the project names? A violation of the guide is `minor`.
- Does the code match nearby code? A difference that is only taste is `nit`.
- Is a formatting change mixed with a behavior change? Report it as `minor`. Ask for the formatting to be a separate commit.
- Does the change add a new compiler or linter warning? If the project's build treats warnings as errors, it is a `blocker`. Otherwise it is a `minor` finding.

#### 2.8 Documentation

- If the change alters how a user builds, tests, or uses the code, is the document updated? A missing update is `minor`.
- If code is deleted, are its docs deleted too?

#### 2.9 Every line

- Read each line of human-written code in the diff.
- Skim generated code and data files. Confirm the generator and its input, not every value.
- If a part is outside your competence (security, concurrency, accessibility), say so in the report, and run the matching check from the Security standards or Testing standards section of this file.

#### 2.10 Context

- Read the whole file that the diff changes, not only the diff.
- Check the change does not add complexity or lower test coverage for the whole module.

#### 2.11 Scope of the change

- Does each changed line trace to the task or to a requirement ID? An unrelated edit is a `minor` finding. Ask for it to be reverted.
- Did the change remove a comment or code that the task does not need? If the author did not explain why, it is a `major` finding.
- Did the change add code that no requirement uses? Report it as `minor`, as in 2.3.

#### 2.12 Assumptions

- Does each choice that the spec left open appear in the task's **Assumptions**, with its reason? A missing record is a `minor` finding.
- Does each assumption that changes behavior the user sees have a matching decision? If not, it is a `blocker`, because the user must decide it.

### Part 3. Findings

Each finding has:

- a severity: `blocker`, `major`, `minor`, or `nit`,
- a location: file and line,
- one sentence that states the defect,
- one sentence that states the fix, or a question if the reviewer does not know.

Severity meaning:

- `blocker`: the change breaks the spec, adds a dependency or interface not in the spec, or makes code health worse. The task fails review.
- `major`: a user or a later developer will meet a defect. The task fails review.
- `minor`: a defect that does not block the task. Fix it in the same task when it is cheap, or record it as a follow-up.
- `nit`: an optional point. It never blocks.

Write each finding with the prefix from the matching severity word. Do not invent a severity.

### Part 4. Good things

Name at least one thing the change does well, with its location. Praise is part of the review. It tells the author which practice to keep.

### Part 5. Output

Use the report template in the Report templates section. The result is:

- `PASS` when no `blocker` or `major` finding is open and every test case passed.
- `FAIL` when a `blocker` or `major` finding is open.
- `BLOCKED` when the review cannot run, and the reason is given.

---
## Testing standards


This file is the method for checking behavior. The verifier runs the commands the spec names, records each exit code, and reports each test case against its requirement. The method follows the Playwright best-practices guide for browser tests.

### Sources

- Playwright, [Best practices](https://playwright.dev/docs/best-practices), read 2026-12-04. Confirmed. Key sentences, quoted: "Each test should be completely isolated from another test and should run independently with its own local storage, session storage, data, cookies etc." and "By using web first assertions Playwright will wait until the expected condition is met." The page also says to test user-visible behavior rather than implementation details, to use `page.route()` for third-party responses, and to control database data.
- Playwright, [Locators](https://playwright.dev/docs/locators), read 2026-12-04. Confirmed. Key sentence, quoted: "We recommend prioritizing role locators to locate elements, as it is the closest way to how users and assistive technology perceive the page." The page calls test ids "the most resilient way of testing" and says they "is not user facing". It says CSS and XPath are "not recommended".
- Playwright best-practices page, CI section. Confirmed: traces run on the first retry in CI. The page advises against `on` because it is "very performance heavy".
- Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), 2025-11-26. Confirmed. The agent tested features end to end in a browser, as a human user would, and found bugs that unit tests and `curl` checks missed. The article reports that native browser dialogs could not be seen through its tool, so such bugs remained.
- Test levels and test design techniques (equivalence partitioning, boundary value analysis, decision tables, state transition). From ISO/IEC/IEEE 29119 and standard test practice. Not checked online in this release.

### 1. Test levels

| Level | Scope | Speed | Proves |
|---|---|---|---|
| Unit | One rule or function, no I/O | Milliseconds | A requirement's rule |
| Integration | One contract across a boundary: a route with its database, a service with a fake dependency | Seconds | An interface in Interfaces |
| End-to-end | One user flow in a real browser or client, through the real UI | Seconds to minutes | An acceptance criterion |
| Security | One threat or check from the threat model | Varies | A security requirement |

Write each check at the lowest level that proves the requirement. Write an end-to-end test for each user flow, because the flow is what the user sees.

### 2. Design the cases

Choose one technique for each case: equivalence partitioning, boundary value analysis, decision table, state transition, error guessing, or pairwise combination. Record the technique with the case. The verifier checks that each case has its technique recorded. A case without a technique is a weak case.

### 3. Write unit and integration tests

- Name each test with the behavior: "rejects a password of 7 characters with invalid_input".
- Use one assertion per behavior. Several assertions are fine when they describe one behavior.
- Use fixtures that create their own data. Do not share mutable state between tests.
- Fake the dependency only at its boundary. Do not fake the code under test.
- Check the failure path with the same care as the success path.
- Confirm each test can fail. Break the rule on purpose in a scratch copy and run the test. A test that still passes is wrong.

### 4. Write end-to-end tests

#### 4.1 Start from the user

Each test starts where the user starts, and it ends where the acceptance criterion ends. Sign in through the form, not through a hidden API, unless the spec names the shortcut.

#### 4.2 Choose locators in this order

Follow the priority in the Playwright locators guide:

1. `getByRole` with the accessible name, for buttons, links, headings, and inputs.
2. `getByLabel` for form fields.
3. `getByPlaceholder` for fields that have a placeholder and no label.
4. `getByText` for non-interactive text such as a message or a heading.
5. `getByAltText` and `getByTitle` for elements that carry those attributes.
6. `getByTestId` when the element has no accessible name and no visible text.
7. CSS or XPath only when no other locator works. Record the reason in the test.

When a role and a test id both identify the element, use the role.

#### 4.3 Wait the right way

- Use web-first assertions: `await expect(locator).toBeVisible()` retries until the condition holds or the timeout ends.
- Do not use `locator.isVisible()` as an assertion. It checks once and does not wait.
- Do not use fixed sleeps or `waitForTimeout`. Wait for the state the user waits for.
- Do not use `first()`, `last()`, or `nth()` to pick an element when a locator can name it.

#### 4.4 Keep the test linear

- Do not put branches or loops in a test that decide what to assert. Each test has one path.
- When a UI element may or may not appear, the spec names it, and the test handles it with an explicit step. Record that step in the test and in the spec.

#### 4.5 Isolate each test

- Each test gets its own browser context. Do not share cookies or storage between tests.
- Create the data a test needs in the test or in a setup step. Remove it afterwards, or reset the test database before the run.
- Sign in once in a setup step, save the state, and reuse it.
- Use `beforeEach` for repeated setup. A little duplication is acceptable when it keeps each test clear.
- Use `page.route()` to fulfill a third-party request. Do not test the third party.

#### 4.6 Run and record

- Run the end-to-end suite in parallel and in a random order when the spec allows it. Report any test that fails only in one order.
- Record a trace for each failing test. In CI, set the trace on the first retry.
- Save a screenshot and the console output for each failing test.
- Run the end-to-end check on the built application, with the command the spec names.

#### 4.7 Check the feature the way a user does

The harness article reports that the agent missed defects until it tested each feature as a user would. A verifier applies the same rule:

- Start the application with the command in the spec.
- Run one basic end-to-end flow before the new tests. If it fails, the environment is broken. Report it and stop. Do not write new tests on a broken base.
- Run each acceptance criterion as a user flow.
- Record what the browser tool could not check, such as a native dialog. Put it under "Not checked".

### 5. Flaky tests

A test that passes on one run and fails on another is flaky. Flakiness is a defect.

- Report each flaky test with its failure output and the number of runs.
- Find the cause in one of these: a race between the test and the page, shared data, a fixed sleep, a time-dependent value, or a test order dependency.
- The spec's quality gate names the policy: fix, quarantine, or accept. The verifier does not choose the policy. Ask the user.
- Never delete an approved test to remove a flake. SpecX rule 9 forbids it.

### 6. Verdicts

- PASS: the command ran and exited with the expected code. The expected code is 0 unless the spec says otherwise.
- FAIL: the command ran and exited with another code. Name the test, file, and line.
- BLOCKED: the command could not run. Name the reason: a missing service, a missing tool, or a missing fixture.

The verdict comes from the exit code. The verifier's reading of the output is a note.

### 7. What to report

For each test case: the requirement ID, the technique, the command, the exit code, the result, and the evidence file for each failure. For each check that did not run, the reason.

---
## Security standards


This file is the method for security checks in the review. It maps the OWASP Top 10:2025 to checks that a feature must pass, and it names the standards the spec must cite. Where this file does not confirm a detail, it says so, and the spec decides the detail.

### Sources

- OWASP, [Top 10:2025](https://top10.owasp.org/2025), read 2026-12-04. Confirmed category names: A01 Broken Access Control; A02 Security Misconfiguration; A03 Software Supply Chain Failures; A04 Cryptographic Failures; A05 Injection; A06 Insecure Design; A07 Authentication Failures; A08 Software or Data Integrity Failures; A09 Security Logging and Alerting Failures; A10 Mishandling of Exceptional Conditions.
- OWASP, [Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/), read 2026-12-04. Confirmed names used here: LLM01:2026 Prompt Injection; LLM03:2026 Excessive Agency; LLM10:2026 Improper Output Handling. The 2025 edition numbered Excessive Agency as LLM06. Cite the edition the spec names.
- OWASP, [Application Security Verification Standard (ASVS)](https://owasp.org/ASVS/). Confirmed: version 5.0.0 is the latest stable version, dated May 2025, from the project's GitHub README. Requirement IDs use the form `v5.0.0-<chapter>.<section>.<requirement>`, for example `v5.0.0-1.2.5`. NOT confirmed in this release: the chapter list and the definition of each level (L1, L2, L3). The spec must name the level, and the verifier must read the level text from the official PDF or CSV before it cites a requirement.
- NIST, [Secure Software Development Framework, SP 800-218](https://csrc.nist.gov/Projects/SSDF). Confirmed practice groups: Prepare the Organization (PO), Protect the Software (PS), Produce Well-Secured Software (PW), Respond to Vulnerabilities (RV). NOT confirmed in this release: the PW task IDs and their text. Cite a practice only by its group until the PDF is read.
- Threat modeling by STRIDE (Microsoft). Not checked online in this release.

### 1. The rules for the reviewer

1. Use the ASVS version and level the spec names. If the spec has no level, record it as an open decision and stop the security checks for that feature.
2. Map each security requirement to one check. Each row of the threat model has a test.
3. Test each trust boundary. A request body, a file, a message, an environment variable, and an AI model's output are trust boundaries.
4. Test authorization, not only authentication. For each protected action, test a user who lacks the permission.
5. Test that errors do not leak details. The response shows the contract's message only.
6. Check secrets in changed files with the scanner the spec names. Report the file and line. Never print the secret.
7. Run the dependency audit the spec names. Report the package, the version, and the advisory ID.
8. Run the static analyzer the spec names on the changed files.
9. Give the reviewer read access and the test command only. The reviewer never edits, pushes, or merges.
10. Report each check the spec requires that did not run, with the reason, under "Not checked".

### 2. OWASP Top 10:2025 checks

For each category, the reviewer checks the listed items when the feature touches that area. A check that does not apply is marked "not applicable" with its reason.

#### A01 Broken Access Control

- Each protected route returns 401 without a session, and 403 or 404 for another user's object, as the spec names.
- Object IDs in a URL are checked against the caller on the server.
- A client-side hide is not treated as an access check.
- Test the boundary: a user who has a role one level below the permission.

#### A02 Security Misconfiguration

- Debug mode is off in the production configuration.
- Default credentials are not present.
- Security headers the spec names are present in responses.
- Error pages show no stack trace.
- Directory listing is off.

#### A03 Software Supply Chain Failures

- Each new dependency is named in the spec, or the task is `blocked`.
- The lock file is updated in the same commit as the dependency change.
- The dependency audit runs with the tool the spec names.
- Build and release steps use the versions the spec pins.

#### A04 Cryptographic Failures

- Passwords use the hashing function the spec names. Test that a stored hash does not equal the password.
- Random values for tokens come from a cryptographically secure source.
- Transport uses TLS for each external call the spec lists.
- No custom cryptography is added.

#### A05 Injection

- SQL, shell, template, and HTML construction use parameters or encoding from the framework.
- Test one payload per injection class the feature accepts, for example a quote character in a search term, and check the query is not changed.
- Output rendered as HTML is encoded by default.

#### A06 Insecure Design

- The threat model in the spec names a mitigation for each boundary.
- Each abuse case has a requirement and a test. Example: repeated sign-in attempts are rate limited.

#### A07 Authentication Failures

- Session cookies have the flags the spec names. Test them in the response headers.
- Logout invalidates the session on the server.
- Sessions expire after the time the spec names.
- Failed sign-in does not reveal whether an account exists, when the spec requires it.
- The rate limit and lockout behave as the spec states, with the exact status codes.

#### A08 Software or Data Integrity Failures

- Data from a client is not trusted for a decision the server must make, such as a price or a role.
- Serialized input is not deserialized into objects from an untrusted source.
- Updates from an external source are verified with a signature or checksum where the spec requires it.

#### A09 Security Logging and Alerting Failures

- Each security event the spec names is logged: failed sign-in, access denial, and permission change.
- Logs contain the event name, the time, and the actor ID. They contain no password, token, or personal data.
- A test checks that the event appears in the log.

#### A10 Mishandling of Exceptional Conditions

- Each error path returns the contract's status and message.
- When a dependency fails, the system fails closed: it denies the action rather than allowing it.
- A timeout, a null value, and an unexpected type each have a test.

### 3. AI features

When the feature sends user text to a model, calls a tool, or acts on model output, add these checks.

- LLM01:2026 Prompt Injection. Test that instructions in user input or retrieved content do not change the tool calls the feature makes. Test with a payload that asks the model to ignore its rules.
- LLM03:2026 Excessive Agency. Each tool the model can call is listed in the spec with its purpose. Each tool has the fewest permissions it needs. A high-impact action requires a human approval step that the test can see.
- LLM10:2026 Improper Output Handling. Model output is encoded or validated before it reaches a shell, a query, or an HTML page.

### 4. Reporting

For each security requirement in the spec, the report has one row:

| Requirement | Check | Method | Exit code or evidence | Result |
|---|---|---|---|---|

Under "Not checked", list each required check that did not run, with the reason. The review never reports a security check as passed when it did not run.

---
## Report templates


### Task review report

File: `.specx/_reviews/<YYYY-MM-DD>-<TASK-ID>.md`. Write it in ASD-STE100.

```markdown
# Review: <TASK-ID> <title>

Date: <YYYY-MM-DD>. Commit: <hash>. Branch: specx/<TASK-ID>. Reviewer: standalone verifier.
Result: PASS | FAIL | BLOCKED.

## Scope
- Files changed: <count>. Outside Files list: <none, or each path>.

## Test cases
| Case | Requirement | Command | Exit code | Result |
|---|---|---|---|---|
| <case> | <ID> | `<command>` | <code> | PASS / FAIL / BLOCKED |

## Failures
- <case>: <file>:<line>. <What the output shows, in one line.>

## Security checks
| Check | Spec requirement | Command or method | Result |
|---|---|---|---|

## Not checked
- <Each required check that did not run, and the reason.>
```

### Milestone review report

File: `.specx/_reviews/<YYYY-MM-DD>-<MILESTONE-ID>.md`.

```markdown
# Milestone review: <MILESTONE-ID> <goal>

Done when: <the observable condition from the spec>.
Result: PASS | FAIL | BLOCKED. Independent: yes | no (reason).

## End-to-end flows
| Flow | Acceptance ID | Command | Exit code | Result | Evidence |
|---|---|---|---|---|---|

## Findings (code review)
| Severity | File:line | Finding | Suggested change |
|---|---|---|---|

## Not checked
- <Each item.>
```

Severity words: `blocker` (the code breaks the spec or health), `major` (a defect a user will meet), `minor` (an improvement that does not block), `nit` (optional style).
