---
name: plan
description: Write one build-ready feature spec for one phase in the .specx App Router tree, with its tasks in tasks.json, for the user to approve. Use for /specx:plan.
---

# SpecX plan

Plan writes one spec for one phase. It writes no application code. Its method is the Planning method section at the end of this file. Follow it before you write the spec.

## Steps

1. Read `.specx/RULES.md`. If it is missing, run `/specx:init` first and stop. Read the Milestones table in `.specx/spec.md`. Stop unless the phase you plan is `approved` there.
2. Read `.specx/spec.md` and each parent `spec.md` down to the target folder.
   - The target folder follows the App Router rule: one feature, one folder, one `spec.md`.
   - Ask the user for the folder if it is not clear. Never overwrite an existing `spec.md`.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`. Stop if it exits with status 1.
4. Frame the outcome in three sentences: user, change, observable result (Planning method, section 1).
5. Read the code the phase touches. Record each finding as `path:line` in Current state (Planning method, section 2).
6. List every big choice as an open decision with options and trade-offs (Planning method, section 3). Ask the user in rounds of up to four. Stop until each answer arrives.
   - Include the ASVS version and level in the decisions.
   - Include each binding quality gate and its failure policy in the decisions.
   - Include the behavior-change test method in the decisions, unless the spec records one.
7. Collect the small choices on one defaults sheet. Show it. Nothing on it applies until the user replies.
8. Write requirements in EARS with numbers, and acceptance criteria with concrete values and design techniques (Planning method, sections 4 and 5).
9. Write the contracts, the error catalog, the data model, and the failure paths (Planning method, sections 6 and 7).
10. Write the threat model and the test strategy (Planning method, section 8). Each threat has a mitigation and a test.
11. Decompose into tasks with files, dependencies, steps, verification, and a done-when (Planning method, sections 9 and 10).
12. Copy `.specx/_templates/spec.md` to the target `spec.md`. Fill every section in order. Write `None: <reason>` where a section does not apply.
13. Write the tasks into `.specx/tasks.json` with status `draft`. Run `specx.py validate`. Fix every problem it reports. Run `specx.py render`.
14. Work through the approval checklist (Planning method, section 13). Fix each failing item.
15. Update `.specx/STATUS.md` with the new spec and its open decisions.
16. Show the spec and its open decisions to the user. Keep the status `draft`.
17. Change the status to `approved` only after the user approves this exact version. Approval lets `/specx:execute` build its tasks.

## Rules for plan

- Plan never answers a decision for the user.
- Plan never writes a behavior, a status code, a message, or a library version that the spec does not decide. It asks.
- Every task names its files. Tasks without a dependency between them never share a file.

---
## Planning method


This file is the method for writing a plan. A plan is good when a model that has never seen the project can build every task from it and its context chain, and the result passes review without rework of the design. Each rule below has a reason. Follow the rules in order.

### Sources

Status is given for each source. Read the source before you cite it in a spec.

- Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents), published 2025-11-26. Confirmed. Key points: one feature per session, a feature list in JSON where only the status field changes, a progress log plus git history, and a clean state at the end of each session.
- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html). Confirmed. Key points: a CL makes one self-contained change. About 100 lines is usually reasonable and 1000 lines is usually too large. Reviewers may reject a change for its size alone.
- Google, [CL descriptions](https://google.github.io/eng-practices/review/developer/cl-descriptions.html). Confirmed. The first line is a short imperative summary. The body says why the change is made and any shortcomings.
- Mavin et al., EARS (Easy Approach to Requirements Syntax), 2009. Not checked online in this release.
- ISO/IEC/IEEE 29148, requirements engineering. Quality attributes: necessary, appropriate, unambiguous, complete, singular, feasible, verifiable, correct, conforming, and traceable. Not checked online in this release.
- OWASP, [Top 10:2025](https://top10.owasp.org/2025) and [Top 10 for LLM Applications 2026](https://genai.owasp.org/top-10-for-llm-applications-2026/). Confirmed category names. Used for the threat checklist in section 8.
- Microsoft, STRIDE threat categories. Not checked online in this release.

### 1. Frame the outcome

Write the Overview in three sentences.

1. Name the user and the situation they are in.
2. Name the change the user gets.
3. Name the observable result that proves success.

Bad: "Improve authentication." Good: "A returning user signs in with email and password and reaches the dashboard in one request. Success: a seeded user can sign in in the browser within 3 seconds at p95 on the staging database."

If the outcome has no observable result, the plan is not ready. Ask the user for the result.

### 2. Ground the plan in the code

Read the code before you design. For each area the phase touches, record in Current state:

- the file and line of the current behavior (`path:line`),
- the callers of the code you will change (search for the function name and the route),
- the tests that already cover it,
- known gaps, TODOs, and shortcuts that the code states.

Do not design from memory of the framework. Use the versions in the lock file.

### 3. Decide before you design

Put every big choice into Decisions before you write Technology or Interfaces. A big choice is one listed in rule 1 of the SpecX rules: behavior, scope, architecture, stack, packages, APIs, data, security, tooling, test strategy, CI, and deployment.

Each decision has:

- the question, in one sentence,
- two or three realistic options with one trade-off each,
- a recommendation with its reason, if you have one,
- the status `open`.

Do not write the design that depends on an open decision. Write the decision and the blocked tasks, and wait for the answer.

### 4. Write requirements that a test can prove

#### 4.1 Quality rules

Each requirement has these properties:

| Property | Test | Bad example | Good example |
|---|---|---|---|
| Singular | One behavior per row | "Sign-in and reset the password" | "WHEN a user submits a password reset email, THE SYSTEM SHALL send one email." |
| Unambiguous | Two readers get one meaning | "Quickly" | "within 300 ms at p95 under 50 requests per second" |
| Verifiable | A test can fail | "The UI is user-friendly" | "WHEN the form has an empty email, THE SYSTEM SHALL show the message `Enter your email.` next to the field." |
| Complete | Every input and error is named | "Handle errors" | A table of each error with status, code, and message |
| Consistent | No two requirements contradict | One rule says 401, another 403 for the same case | One status per case, checked across the spec |
| Traceable | It has an ID and a source | No ID | `AUTH-R3`, source `user, 2026-12-04` |

#### 4.2 EARS patterns

Use one pattern per requirement. Each pattern has one SHALL.

| Pattern | Form | Example |
|---|---|---|
| Ubiquitous | THE SYSTEM SHALL `<response>`. | THE SYSTEM SHALL hash every password with argon2id before storage. |
| Event-driven | WHEN `<trigger>`, THE SYSTEM SHALL `<response>`. | WHEN a user submits the login form with a valid password, THE SYSTEM SHALL create a session. |
| State-driven | WHILE `<state>`, THE SYSTEM SHALL `<response>`. | WHILE the account is locked, THE SYSTEM SHALL reject each sign-in attempt with HTTP 423. |
| Unwanted behavior | IF `<condition>`, THEN THE SYSTEM SHALL `<response>`. | IF five sign-in attempts fail within 15 minutes, THEN THE SYSTEM SHALL lock the account for 15 minutes. |
| Optional feature | WHERE `<feature is included>`, THE SYSTEM SHALL `<response>`. | WHERE single sign-on is enabled, THE SYSTEM SHALL redirect unknown domains to the identity provider. |

Keep each requirement under 25 words. Split a longer requirement into two numbered requirements.

#### 4.3 Numbers, not adjectives

Replace each adjective with a unit and a condition.

- "fast" becomes "within 300 ms at p95 with 50 concurrent users"
- "secure" becomes a named check, such as "passes OWASP ASVS level 2 requirement V2.1.1" once the level is decided
- "scalable" becomes "supports 10000 active sessions with no change to the schema"
- "accessible" becomes "meets WCAG 2.2 level AA for the focus order and contrast of this form, checked by the review skill"

If you cannot name a number, ask the user. Do not invent a threshold (SpecX rule 9).

### 5. Derive the acceptance criteria

Each acceptance criterion is one scenario with concrete values. Write it as Given, When, Then.

```text
AUTH-AC1 (proves AUTH-R1, AUTH-R2) · e2e
- Given a user "ada@example.test" with password "Correct-horse-1" and a verified email
- When the user submits the login form with that email and password
- Then the browser shows /dashboard, and the cookie "session" has HttpOnly, Secure, and SameSite=Lax
```

#### 5.1 Choose the test cases with design techniques

Use these techniques to find the values. They come from ISO/IEC/IEEE 29119 test design and standard test practice.

- **Equivalence partitioning.** Split each input into classes the system treats the same way. Example for password length 8 to 128: invalid below 8, valid 8 to 128, invalid above 128. Write one value per class.
- **Boundary value analysis.** Test each edge of each class: 7, 8, 128, 129. Boundaries cause most input defects.
- **Decision table.** For rules with several conditions, list every combination that matters. Example: valid password and locked account, valid password and unlocked account, wrong password and locked account. Each row is one criterion.
- **State transition.** For a state machine, list each state, each event, and the result. Cover every valid transition and each invalid one that the spec names.
- **Error guessing.** List the failures you expect: an empty value, a value with a space, a duplicate, a timeout, a missing dependency, a race between two requests. Each one that the spec should handle gets a criterion.
- **Pairwise combinations.** When several options combine, cover each pair of option values at least once. Use it when the full product is too large.

Record the technique next to each group of criteria, so a reviewer sees why the cases exist.

#### 5.2 Worked example

Rule: the password has 8 to 128 characters.

| Case | Value length | Technique | Expected |
|---|---|---|---|
| P1 | 7 | Boundary below | 400 `invalid_input`, message "Use at least 8 characters." |
| P2 | 8 | Boundary, lower valid | 200 with a session |
| P3 | 128 | Boundary, upper valid | 200 with a session |
| P4 | 129 | Boundary above | 400 `invalid_input` |
| P5 | 0 | Equivalence, empty | 400 `invalid_input`, message "Enter your password." |

### 6. Write the contracts completely

For each interface, state:

- the route, method, or event name,
- every input with its type, required flag, format, and maximum size,
- the success response and its status,
- every error: status, code, message, and the condition,
- side effects: what is written, sent, or logged,
- idempotency: whether a repeat call is safe, and how it is keyed,
- timeouts and retries for each outbound call, with the backoff values as numbers.

The error catalog is the most frequent gap. Write one row for each failure the code can return, including validation, authorization, not found, conflict, rate limit, dependency timeout, and internal error. An implementer who must guess a status code produces a bug.

### 7. Write the data model and the failure paths

#### 7.1 Data

For each entity, list the fields with type, nullability, default, unique and foreign-key constraints, indexes, and retention. Write the migration order and its rollback. A migration that cannot roll back needs an open decision.

#### 7.2 Failure paths

For each external dependency, write this table row:

| Failure | How the system detects it | What the user sees | What is logged | Recovery |
|---|---|---|---|---|

Cover at least: the dependency is down, the dependency is slow, the dependency returns an unexpected shape, the request is repeated, and two requests race for the same row. Each row names one behavior.

### 8. Write the security and test sections

#### 8.1 Threat model

For each feature, list its trust boundaries: where data enters from a user, another service, a file, or an AI model. For each boundary, use the categories below to find threats. Each threat gets one mitigation and one requirement or test that proves it.

| Category | Question for the boundary | Example requirement |
|---|---|---|
| Spoofing | Can someone act as another user? | IF the session token is missing or expired, THEN THE SYSTEM SHALL return HTTP 401. |
| Tampering | Can someone change data in transit or at rest? | WHEN a request changes an order, THE SYSTEM SHALL verify the order belongs to the caller. |
| Repudiation | Can someone deny an action? | WHEN a user deletes a project, THE SYSTEM SHALL write an audit event with the user ID and time. |
| Information disclosure | Can someone read data they should not? | IF a user requests another user's profile, THEN THE SYSTEM SHALL return HTTP 404. |
| Denial of service | Can someone exhaust a resource? | IF 20 requests from one IP arrive within 60 seconds, THEN THE SYSTEM SHALL return HTTP 429. |
| Elevation of privilege | Can a user gain a permission they lack? | WHILE the user lacks the admin role, THE SYSTEM SHALL reject calls to `/api/admin/*` with HTTP 403. |

Map each category to the OWASP Top 10:2025 category it covers, in the Security section of the spec, for example A01:2025 Broken Access Control for elevation of privilege.

#### 8.2 Test strategy

State the test method in the spec as a decision. Then list the levels:

- unit tests for each rule in Requirements,
- integration tests for each contract in Interfaces,
- end-to-end tests for each user flow in Acceptance criteria, using the framework's recommended locators and waits,
- security tests for each threat in 8.1,
- the commands for each level, and the expected exit code.

Name the fixtures and how each test creates and removes its data. A test strategy without commands is not finished.

### 9. Decompose into tasks

#### 9.1 Vertical slices

A task changes the system in a way the user can run and check. A task that only adds a helper function that nothing calls yet is a horizontal slice. Prefer vertical slices. Example: "sign in with email and password, end to end" is a slice. "create the password hasher" is a layer. Use layers only as steps inside a slice.

#### 9.2 Size

A task is small enough for one reviewer to read in one sitting. Google's guidance on small CLs gives about 100 lines as reasonable and about 1000 as usually too large. Use these checks:

- one behavior change per task,
- one area of files per task,
- the tests for the behavior are in the same task,
- one reviewer can understand the diff without a meeting.

Split the task when a check fails. Splitting methods, in the order Google's guide recommends:

1. Move refactoring into its own task before the feature task.
2. Split by file when the change touches a shared type and its users: first the type, then the users.
3. Split by layer with a stub when two layers are built by different tasks.
4. Split vertically by user flow when the feature has independent flows.

#### 9.3 Dependencies and files

- `Depends on` lists the task IDs that must be `done` or `in-review` first.
- `Files` lists every path the task may change, including tests. It is never empty for a `todo` task.
- Two tasks with no dependency between them never share a file. If they must, add a dependency.
- Shared generated files (lock files, route manifests, schema snapshots) belong to one task. The task that owns them runs first.
- Tasks that change the schema run before the tasks that use it.

The graph must have no cycle. `specx.py validate` checks this.

#### 9.4 Milestones

A milestone is a set of tasks that ends in a state a person can run. Write `Done when` as a test the user can perform: "a seeded user signs in and reaches /dashboard." Do not write a milestone whose only result is a file.

### 10. Write each task so a model can build it

Each task has:

- **Covers:** requirement and acceptance IDs,
- **Files:** the paths it may change,
- **Depends on:** task IDs,
- **Steps:** numbered, one action per step, each naming the design subsection it implements,
- **Verification:** the exact command and the expected result,
- **Done when:** one observable condition.

Good step: "3. Return HTTP 423 with code `account_locked` when the account lock is active (6.3, error table)."
Bad step: "3. Handle the locked case properly."

Steps do not contain code. They name the contract the code must meet.

### 11. Anti-patterns

- A requirement with no number, such as "fast", "robust", or "user-friendly".
- A design section that names a library without a version or a decision ID.
- An error that is named but has no status code or message.
- A task that says "and" between two behaviors. Split it.
- A plan that has no test command for a task.
- A task list that repeats the spec instead of naming the files.
- A plan written after the code. A plan describes what will be built, and Current state records what exists.
- Acceptance criteria that repeat the requirement with no values.
- An assumption that changes behavior. Behavior is a decision, not an assumption.

### 12. Procedure

1. Read `.specx/RULES.md`, `.specx/spec.md`, and each parent spec.
2. Frame the outcome (section 1).
3. Read the code (section 2). Fill Current state.
4. List the big choices (section 3). Ask the user. Wait for each answer.
5. Write requirements (section 4) and acceptance criteria with design techniques (section 5).
6. Write contracts, data, and failure paths (sections 6 and 7).
7. Write security and test strategy (section 8). Ask for the level and the test method if the spec does not record them.
8. Decompose into tasks (section 9). Write each task (section 10).
9. Write the tasks into `.specx/tasks.json` as `draft`. Run `specx.py validate`.
10. Check the list below. Fix every failure.
11. Show the spec and its open decisions. Keep `draft` until the user approves.

### 13. Approval checklist

- Every requirement has an ID, one SHALL, a number, and a source.
- Every acceptance criterion has concrete values and names its requirements.
- Every error has a status, code, message, and condition.
- Every big choice has an answered decision, or the tasks that need it are `draft`.
- The threat model names a mitigation and a test for each threat.
- The test strategy has a command for each level.
- Every task has files, depends-on IDs, steps that name design sections, a verification command, and a done-when.
- No two independent tasks share a file.
- The graph has no cycle, and `validate` passes.
- No step asks the executor to decide a behavior.
