---
id: BOARD
title: Task board
status: approved
version: 5
parent: ROOT
depends_on: []
---

# BOARD: Task board

The phase spec for the SpecX task board. Its decisions are ROOT-D60 to ROOT-D78 in the root spec. Its milestone is BOARD-M1 in the root spec.

## 1. Overview

**Purpose:** The board shows the SpecX task list as a build board. The user sees each task's status, priority, and agent. The user sets the order of work by drag or by keyboard, so an agent picks up the next task.

**In scope:**

- A TypeScript board page with status lanes, priority bands, and cards.
- Priority and rank fields in `tasks.json`, with validation.
- A single HTML page the user opens to view the board. The page reads its data from `.specx/board/index.html`.
- Unit and end-to-end tests, and CI checks.

**Out of scope:**

- Moving, reordering, or changing a task from the board (BOARD-D13). Changes go through `specx.py task set`.
- A server of any kind (BOARD-D13).
- A hosted or multi-user board.
- Editing a spec from the board.

## 2. Context chain

Inherits everything in [spec.md](../spec.md).

**Overrides:** None.

The parent decisions that apply here are ROOT-D60 (TypeScript), ROOT-D62 (priority levels), ROOT-D65 (ASVS 5.0, level 1), ROOT-D66 (port 8787), ROOT-D67 (test levels), ROOT-D68 (default priority), ROOT-D69 (priority bands), ROOT-D70 (integer rank), ROOT-D71 (origin check), ROOT-D72 (Python server), ROOT-D73 (TypeScript 6.0.3 exact), ROOT-D74 (npm), ROOT-D75 (Playwright), ROOT-D76 (CI on every pull request), ROOT-D77 (blocking failures), and ROOT-D78 (Node 24 LTS).

## 3. Current state

Observed at version 5, on branch `specx/board-artifact`.

- `specx.py render` writes `.specx/board/index.html`. The file holds the page, and the current tasks as JSON inside it.
- The page is built by `tsc` into `plugins/specx/board/index.js`. The template is `plugins/specx/board/index.html`.
- `specx.py` has no server. `task set` accepts `--priority` and `--rank`, and renders the page after each change.
- `plugins/specx/scripts/test_specx.py` has the Python unit tests. The page has TypeScript unit tests and Playwright end-to-end tests.

## 4. Requirements

| ID | Type | Requirement | Source |
|---|---|---|---|
| BOARD-R1 | Functional | WHEN the user opens `.specx/board/index.html` in a browser, THE SYSTEM SHALL show every task in its status lane and priority band. | ROOT-D61, BOARD-D13 |
| BOARD-R2 | Functional | THE SYSTEM SHALL store the `priority` of a task as one of `urgent`, `high`, `medium`, or `low`. | ROOT-D62 |
| BOARD-R3 | Functional | IF a task has no `priority`, THEN THE SYSTEM SHALL treat its priority as `medium`. | ROOT-D68 |
| BOARD-R4 | Functional | THE SYSTEM SHALL store `rank` as a whole number from 1, unique within each status and priority band. | ROOT-D70 |
| BOARD-R5 | Functional | IF a task has no `rank`, THEN THE SYSTEM SHALL show it after the ranked tasks of its band, in `tasks.json` order. | BOARD-D3 |
| BOARD-R6 | Functional | THE SYSTEM SHALL show one lane per status from draft to done, and one collapsed lane for cancelled tasks at the end. | Defaults sheet, accepted 2026-12-04 |
| BOARD-R7 | Functional | THE SYSTEM SHALL show each status lane with four priority bands, in the order urgent, high, medium, and low. | ROOT-D69 |
| BOARD-R8 | Functional | THE SYSTEM SHALL order the cards of a band by rank, from 1 upward. | ROOT-D70 |
| BOARD-R9 | Functional | THE SYSTEM SHALL order the cards of the done lane by `updated`, newest first. | Defaults sheet, accepted 2026-12-04 |
| BOARD-R10 | Security | THE SYSTEM SHALL build every board text with `textContent`, and SHALL NOT use `innerHTML` in the page code. | Current code, `index.html` |
| BOARD-R11 | Security | THE SYSTEM SHALL render a PR value as a link only when it starts with `https://` or `http://`. | Current code, `index.html` |
| BOARD-R12 | Security | IF task data contains the character `<`, THEN `specx.py render` SHALL write it as `\u003c` inside the page, so that no task text ends the data element. | BOARD-D13 |
| BOARD-R13 | Functional | IF the page finds no task data, THEN THE SYSTEM SHALL show no task and show "The task data is missing. Run `specx.py render` and open the page again." | BOARD-D13 |
| BOARD-R14 | Security | THE SYSTEM SHALL make no network request when the page runs. | BOARD-D13 |
| BOARD-R15 | Functional | WHEN `specx.py render` runs, THE SYSTEM SHALL write `.specx/board/index.html` with the current tasks, and SHALL NOT write any other board file. | BOARD-D13 |
| BOARD-R16 | Functional | THE SYSTEM SHALL NOT let the page change a task. Changes go through `specx.py task set`. | BOARD-D13 |

Withdrawn by BOARD-D13: BOARD-R12 to BOARD-R24, BOARD-R27 to BOARD-R29, and BOARD-R33 of version 2. Those rows described moves and the local server. They do not apply.

## 5. Acceptance criteria

**BOARD-AC1** (proves BOARD-R1, BOARD-R6, BOARD-R7) · e2e

- Given a `todo` task at `medium` rank 1 and a `todo` task at `urgent` rank 1
- When the user opens `index.html` from a `file://` address
- Then the `urgent` task is in the `urgent` band of the To do lane, and the `medium` task is in the `medium` band

**BOARD-AC2** (proves BOARD-R8) · e2e

- Given two `medium` tasks in To do, with ranks 2 and 1
- When the page opens
- Then the rank 1 task is first in the band

**BOARD-AC3** (proves BOARD-R9) · e2e

- Given two done tasks with `updated` values of 2026-12-01 and 2026-12-03
- When the page opens
- Then the 2026-12-03 task is first in the done lane

**BOARD-AC4** (proves BOARD-R6) · e2e

- Given one cancelled task
- When the page opens
- Then the cancelled lane is last, closed, and its summary reads "Cancelled (1)"

**BOARD-AC5** (proves BOARD-R11) · e2e

- Given one task with an `https://` PR and one with a `javascript:` PR
- When the page opens
- Then the first card has a link, and the second card has no link

**BOARD-AC6** (proves BOARD-R14, BOARD-R16) · e2e

- Given one `draft` task
- When the page opens, and the user drags the card into To do
- Then the page makes no request except `file://` requests, and `tasks.json` still shows `draft`

**BOARD-AC7** (proves BOARD-R12, BOARD-R15) · unit

- Given a task whose title contains `</script>`
- When `specx.py render` runs
- Then the page does not contain `</script><img`, and it contains `\u003c/script>`

**BOARD-AC8** (proves BOARD-R13) · e2e

- Given the page file has no task data
- When the page opens
- Then it shows the missing-data message and no card

**BOARD-AC11** (proves BOARD-R2, BOARD-R3, BOARD-R4) · unit

- Given a `tasks.json` where one task has priority `critical`, another has rank 0, and two tasks in the same band have rank 1
- When `validate` runs
- Then it reports three problems, one for each defect

## 6. Design

### 6.1 Architecture

```mermaid
flowchart LR
  C[specx.py task set, render] -- writes --> T[(.specx/tasks.json)]
  C -- writes --> H[.specx/board/index.html, page and data]
  U[User's browser] -- opens file --> H
```

- The page is one HTML file. It holds the page code, the styles, and the task data.
- The page code is built by `tsc` into `plugins/specx/board/index.js`. `render` puts it into the template `plugins/specx/board/index.html`.
- The page never reads a file or a URL. It reads its own data element.
- The file is written again after each `task set`, so the page shows the current state after the user reopens it.

### 6.2 Technology

| Need | Choice | Version | Decision |
|---|---|---|---|
| Page language | TypeScript, no framework, compiled by `tsc` | 6.0.3, exact | ROOT-D60, ROOT-D73 |
| Page output | `plugins/specx/board/index.js`, committed | Not applicable | ROOT-D60 |
| Render | Python standard library, in `specx.py` | The Python the plugin already uses | ROOT-D72 |
| Package manager | npm, `package-lock.json` committed | The npm of Node 24 | ROOT-D74 |
| Runtime for build and tests | Node.js | 24.23.0 | ROOT-D78, BOARD-D4 |
| Unit tests, page code | Node built-in test runner, `node --test` | With Node 24 | ROOT-D67 |
| Unit tests, render | Python `unittest` | The Python the plugin already uses | ROOT-D67 |
| End-to-end test | `@playwright/test`, pinned | 1.65.2 | ROOT-D75, BOARD-D4 |

### 6.3 Interfaces

**CLI**

- `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . render` writes `.specx/board/index.html`. It prints the path.
- `task set` accepts `--priority <urgent|high|medium|low>` and `--rank <n>`. Errors: "priority must be one of: urgent, high, medium, low." and "rank must be a whole number from 1."

**Data element.** The page reads one element: `<script id="specx-data" type="application/json">`. Its content is `{"generatedAt": "<UTC time>", "tasks": [...]}`. The `<` character is written as `\u003c`.

### 6.4 Data model

**Fields in each task in `tasks.json`**

| Field | Type | Nullable | Default | Rule |
|---|---|---|---|---|
| `priority` | string | No, when stored | `medium` when absent | One of `urgent`, `high`, `medium`, `low`. |
| `rank` | integer | Yes, absent before the first set | None | A whole number from 1. Unique within (`status`, `priority`). |

**Validation rules**

- A `priority` outside the four levels is a problem.
- A `rank` that is not an integer of 1 or more is a problem.
- Two ranked tasks with the same `status`, `priority`, and `rank` is a problem. The message names both IDs (BOARD-D7).
- The messages are "<ID> has an unknown priority.", "<ID> has an invalid rank.", and "<ID> and <ID> have the same rank in <status>/<priority>." (BOARD-D6).
- The `task set` message "Nothing to change" keeps its text (BOARD-D8).

**Migration.** None. Old tasks stay valid.

### 6.5 Flows

**View** (BOARD-R1)

1. The user opens `.specx/board/index.html` in a browser.
2. The page reads the data element.
3. The page draws each lane, each band, and each card, in the order of §4.
4. When the data element is missing, the page shows the message of BOARD-R13.

**Change** (BOARD-R16)

1. The agent or the user runs `specx.py task set <ID> ...`.
2. The command validates `tasks.json`, writes it, and writes `.specx/board/index.html`.
3. The user reopens the page to see the change.

### 6.6 Error handling

| Failure | What the user sees | Recovery |
|---|---|---|
| The page has no data element | BOARD-R13 message | Run `specx.py render`, then reopen the page. |
| `tasks.json` is invalid | `render` prints the problem and stops | Fix `tasks.json`, then run `render`. |
| Task text contains `</script>` | The text shows as text (BOARD-R12) | None needed. |

### 6.7 Configuration

None. The page has no setting.

### 6.8 Security

**Standard.** OWASP ASVS 5.0, level 1 (ROOT-D65). The executor copies the requirement IDs from the ASVS 5.0 list before review. The ID list is not in this spec. Not checked.

**Threat model**

| Category | Threat | Mitigation | Proof |
|---|---|---|---|
| Tampering | Task text runs as code | `textContent` only (BOARD-R10). `<` is escaped in the data (BOARD-R12). | BOARD-AC7, the grep check in §6.9 |
| Unsafe link | A PR value starts a `javascript:` link | `https://` or `http://` only (BOARD-R11) | BOARD-AC5 |
| Information disclosure | The page sends task data to another site | No network request (BOARD-R14) | BOARD-AC6 |
| Elevation of privilege | The page changes a task | The page has no change code (BOARD-R16) | BOARD-AC6 |

**Content security policy.** The page sets `default-src 'none'`, with `script-src 'unsafe-inline'` and `style-src 'unsafe-inline'`. The page is one file, so its script and styles are inline. No other source is allowed. `img-src data:` is allowed. Reason: BOARD-R14.

**Input.** The page has no input field. `render` reads only `tasks.json`.

**Secrets.** None.

### 6.9 Testing strategy

| Level | Scope | Command | Proves |
|---|---|---|---|
| Unit, Python | Validation, `task set` options, render output | `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'` | BOARD-R2 to BOARD-R4, BOARD-R12, BOARD-R15, BOARD-AC7, BOARD-AC11 |
| Unit, TypeScript | Band and rank order, link check, text building, data reading | `npm --prefix plugins/specx/board test` | BOARD-R3, BOARD-R5 to BOARD-R11, BOARD-R13 |
| Typecheck | All page code | `npm --prefix plugins/specx/board run typecheck` | BOARD-R10 |
| End-to-end | Opening the file, lanes, order, links, no request | `npm --prefix plugins/specx/board run e2e` | BOARD-AC1 to BOARD-AC6, BOARD-AC8 |

**Security checks.** The grep check `grep -rn "innerHTML" plugins/specx/board/src` must find nothing and exit with status 1. The e2e test BOARD-AC6 checks the network.

**Fixtures.** Each test creates its own project folder, writes its `tasks.json`, runs `render`, and removes the folder at the end.

### 6.10 Quality gates

| Gate | Criterion or threshold | Exact command | Run point | Failure policy | Decision |
|---|---|---|---|---|---|
| Typecheck | Zero TypeScript errors | `npm --prefix plugins/specx/board run typecheck` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| Unit tests, Python | All tests pass | `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| Unit tests, TypeScript | All tests pass | `npm --prefix plugins/specx/board test` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| End-to-end | All tests pass | `npm --prefix plugins/specx/board run e2e` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| Dependency audit | No high or critical advisory | `npm --prefix plugins/specx/board audit --audit-level=high` | Every pull request, in CI | Block | BOARD-D2 |

### 6.11 Observability

None. The page does not log.

### 6.12 Performance and limits

None. BOARD-D5 asks for one.

### 6.13 Migration and rollout

1. Release the board with plugin version 2.8.0.
2. The board page is `.specx/board/index.html`. Run `specx.py render` to write it. Projects on version 2.7 or earlier have `tasks.js` and `tasks.json` in `.specx/board/`. Those files are not used.
3. Rollback: install version 2.7.0. Not checked.

## 7. Shared with children

None: no children yet.

## 8. Children

None: no children yet.

## 9. Decisions

Board decisions ROOT-D60 to ROOT-D78 are answered in [the root spec](../spec.md). The decisions below belong to this spec. The user delegated all five on 2026-12-04, so the agent chose each one. Each choice is shown for approval.

### BOARD-D1: Behavior-change test method

- **Status:** answered by delegation (2026-12-04)
- **Question:** Which method should each behavior change follow?
- **Options:**
  1. Test first. Write a failing test for each requirement, then the code that makes it pass.
  2. Code first, then tests, in the same task.
- **Recommendation:** Option 1. Each test is shown to fail before the code exists, so a test that always passes is caught.
- **Answer:** "You decide" (user, 2026-12-04). Agent choice: option 1, test first. Each test fails before its code exists.
- **Affects:** All tasks BOARD-T1 to BOARD-T8. They stay `draft` until this is answered.

### BOARD-D2: Dependency audit gate

- **Status:** answered by delegation (2026-12-04)
- **Question:** What should `npm audit` do in CI?
- **Options:**
  1. Block the pull request on a high or critical advisory.
  2. Block the pull request on a critical advisory only.
  3. Show the result and do not block.
  4. Do not run `npm audit`.
- **Recommendation:** Option 1 for a tool that will run on developer machines.
- **Answer:** "You decide" (user, 2026-12-04). Agent choice: option 1, block on a high or critical advisory.
- **Affects:** BOARD-T4, BOARD-T8

### BOARD-D3: Confirm the behaviors marked as agent readings

- **Status:** answered by delegation (2026-12-04)
- **Question:** Confirm each behavior that is not in an answered decision: BOARD-R5 (order of tasks without a rank), BOARD-R15 (done and cancelled tasks do not move), BOARD-R16 (a refused move returns the card), BOARD-R17 and BOARD-R18 (keyboard moves), BOARD-R23 and BOARD-R24 (body limits), BOARD-R28 (refused invalid move), and BOARD-R33 (focus ring).
- **Options:**
  1. Confirm all of them as written.
  2. Change one or more. Name the requirement and the new behavior.
- **Recommendation:** Option 1.
- **Answer:** "You decide" (user, 2026-12-04). Agent choice: option 1, all behaviors confirmed as written.
- **Affects:** BOARD-T2, BOARD-T3, BOARD-T4, BOARD-T5

### BOARD-D4: Exact versions of Node.js and Playwright

- **Status:** answered by delegation (2026-12-04)
- **Question:** The line is set (Node 24 LTS, ROOT-D78; `@playwright/test`, ROOT-D75). Which exact patch versions should the build pin?
- **Options:**
  1. Build day: pin the newest stable patch of each line, and list the versions in the final report for review.
  2. Ask me for each exact version before the build starts.
- **Recommendation:** Option 2. A version is a package choice, and SpecX rule 1 puts package choices with the user.
- **Answer:** "You decide" (user, 2026-12-04). Agent choice: option 1, the newest stable patch of Node 24 LTS and of `@playwright/test` on build day. The exact versions go in the final report for your review before any merge. The agent changed its recommendation from option 2 to option 1 because you delegated the choice.
- **Affects:** BOARD-T4, BOARD-T7

### BOARD-D5: Performance target for the board

- **Status:** answered by delegation (2026-12-04)
- **Question:** Should the board have a performance target?
- **Options:**
  1. None. The board handles the current number of tasks.
  2. A target you name, for example a response time for a move at a given task count.
- **Recommendation:** Option 1 until the task count grows.
- **Answer:** "You decide" (user, 2026-12-04). Agent choice: option 1, no performance target until the task count grows.
- **Affects:** §6.12, BOARD-T3

### BOARD-D6: Wording of the validation messages

- **Status:** answered (2026-12-04)
- **Question:** Which wording should the three new validation messages use?
- **Answer:** "Use the proposed wording (Recommended)" (user, 2026-12-04). The messages are in §6.4.
- **Affects:** BOARD-T1

### BOARD-D7: Unranked tasks as duplicates

- **Status:** answered (2026-12-04)
- **Question:** Should two tasks with no rank count as duplicates?
- **Answer:** "No, only ranked tasks can clash (Recommended)" (user, 2026-12-04). Only ranked tasks are checked for duplicates.
- **Affects:** BOARD-T1, BOARD-R4

### BOARD-D8: Text of the "Nothing to change" message

- **Status:** answered (2026-12-04)
- **Question:** Should the `task set` message list the new options?
- **Answer:** "Leave it as is (Recommended)" (user, 2026-12-04). The text stays unchanged.
- **Affects:** BOARD-T1

### BOARD-D9: Where a queued card lands in To do

- **Status:** answered (2026-12-04)
- **Question:** Where should a draft card go when it is queued into To do: at the end of the To do band for its priority, or keep its old rank and be refused on a collision?
- **Options:**
  1. Append to the end of the To do band for its priority, and renumber the draft band. Recommended.
  2. Keep its old rank. The move is refused when that rank is taken in To do.
- **Answer:** "Go with option A" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD-T2, BOARD-R12

### BOARD-D13: The board is a page the user opens, with no server

- **Status:** answered (2026-12-05)
- **Question:** Should the board keep a local server, or should it be a page the user opens?
- **Options:**
  1. Keep the server of BOARD-D10. Moves go through `specx.py board` on port 8787.
  2. A single HTML page that the user opens to view the board. No server. Changes go through `specx.py task set`.
- **Answer:** "I dont want a server for the board, i want it to be a typescript which the user can open to view the current board for the user instead of them running a server, its like an artifact in claude." (user, 2026-12-05). Selected: option 2. Plugin version 2.8.0.
- **Affects:** BOARD-R1, BOARD-R12 to BOARD-R16, §4, §5, §6. Supersedes BOARD-D10 and BOARD-D11. BOARD-D12 still applies to the code of PR #42 and PR #43.

### BOARD-D10: Moves through the server

- **Status:** answered (2026-12-05)
- **Question:** Should the page keep drag and keyboard moves through the server, or become read-only?
- **Options:**
  1. Read-only. The page only shows `tasks.json`. Changes go through `specx.py task set` or an agent.
  2. Keep moves through the server. `specx.py board` runs on 127.0.0.1:8787, as in BOARD-T3.
- **Answer:** "Keep moves through the server" (user, 2026-12-05). Selected: option 2.
- **Affects:** BOARD-R13 to BOARD-R24, §6.3, §6.5
- **Superseded:** by BOARD-D13 (2026-12-05). The answer stays as the record.

### BOARD-D11: Where the page reads its data

- **Status:** answered (2026-12-05)
- **Question:** Should the page read `tasks.json` directly, or should the JSON be built into one file?
- **Options:**
  1. Load `.specx/tasks.json` directly. The page fetches a JSON file next to it, as a built artifact reads its data. Serve it through `specx.py board`.
  2. Embed the JSON in the built file. A build step writes the data into one HTML file. It opens from `file://`, but it must be rebuilt after each change.
- **Answer:** "Load .specx/tasks.json directly" (user, 2026-12-05). Selected: option 1. The user's request was: "The board should be created similar to how artifacts are created a typescript single page which just reads from json, dont using specx directly build it". Consequence: a page opened from a file cannot read the tasks (BOARD-R1).
- **Affects:** BOARD-R1, BOARD-R25, BOARD-R32, BOARD-AC9, BOARD-AC10, §6.1, §6.3, §6.5
- **Superseded:** by BOARD-D13 (2026-12-05). The answer stays as the record.

### BOARD-D12: What happens to the code from PR #42

- **Status:** answered (2026-12-05)
- **Question:** Should the current BOARD code (PR #42, merged) be replaced in a new pull request, or should a new page sit next to it?
- **Options:**
  1. Replace it in a new pull request. The page reads `tasks.json`, and the old `tasks.js` path is removed.
  2. Keep it and add a new page beside it.
- **Answer:** "Replace it in a new PR" (user, 2026-12-05). Selected: option 1.
- **Affects:** BOARD-T9

## 10. Milestones

| ID | Goal | Done when | Tasks |
|---|---|---|---|
| BOARD-M1 | The board works end to end: priority bands, drag and keyboard moves, the queue rule, and the three CI checks | Open `specx.py board`, drag a card into another band, and see the new priority in `.specx/tasks.json`. The three CI checks pass on a pull request. | BOARD-T1 to BOARD-T8 |

## 11. Tasks

### BOARD-T1: Add priority and rank fields and their validation

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R2, BOARD-R3, BOARD-R4, BOARD-AC11
- **Depends on:** None
- **Files:** `plugins/specx/scripts/specx.py`, `plugins/specx/scripts/test_specx.py`, `plugins/specx/templates/layout/_templates/tasks.md`
- **Verification:** `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'`: exit status 0

**Steps**

1. Add `PRIORITIES = ("urgent", "high", "medium", "low")` next to `STATUSES` (§6.4).
2. Add the validation rules of §6.4 to `problems` (BOARD-AC11).
3. Add `--priority` and `--rank` to `task set` with the errors in §6.3.
4. Add the two fields to `_templates/tasks.md`.

**Done when:** BOARD-AC11 passes, and `validate` reports the three defects of BOARD-AC11.

### BOARD-T2: Move a task by band, rank, or queue

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R10, BOARD-R11, BOARD-R12, BOARD-R13, BOARD-R14, BOARD-R15, BOARD-R27, BOARD-R28, BOARD-AC12
- **Depends on:** BOARD-T1
- **Files:** `plugins/specx/scripts/specx.py`, `plugins/specx/scripts/test_specx.py`
- **Verification:** `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'`: exit status 0

**Steps**

1. Add a function `move_task` that runs the renumbering algorithm of §6.4.
2. Add the queue rule of §6.5 to `move_task`, with the errors of §6.3.
3. Run `move_task` under the `.tasks.lock` lock, and validate before the write (BOARD-R27, BOARD-R28).
4. Add one log entry per changed field. A move with no change writes no entry.

**Done when:** BOARD-AC12 passes, and the queue rule passes its unit tests.

### BOARD-T3: Serve the board from specx.py board

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R19, BOARD-R20, BOARD-R21, BOARD-R22, BOARD-R23, BOARD-R24, BOARD-R25, BOARD-R26, BOARD-R29, BOARD-AC6, BOARD-AC7, BOARD-AC8, BOARD-AC10
- **Depends on:** BOARD-T2
- **Files:** `plugins/specx/scripts/specx.py`, `plugins/specx/scripts/test_specx.py`
- **Verification:** `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'`: exit status 0

**Steps**

1. Add the `board` subcommand. Bind `127.0.0.1` on `BOARD_PORT` (§6.7). Print the URL.
2. Add the routes of §6.3. Serve only the three named files (BOARD-R25).
3. Add the Origin and Host checks, the body limit, and the content type check, with the error codes of §6.3.
4. Add the three headers of BOARD-R26 to every response.
5. Map each unexpected error to the generic 500 response (BOARD-R29).

**Done when:** BOARD-AC6, BOARD-AC7, BOARD-AC8, and BOARD-AC10 pass.

### BOARD-T4: Build the TypeScript board page

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R1, BOARD-R6, BOARD-R7, BOARD-R8, BOARD-R9, BOARD-R30, BOARD-R31, BOARD-R32, BOARD-R33, BOARD-AC9
- **Depends on:** BOARD-T3
- **Files:** `plugins/specx/board/index.html`, `plugins/specx/board/src/render.ts`, `plugins/specx/board/src/types.ts`, `plugins/specx/board/src/index.ts`, `plugins/specx/board/tsconfig.json`, `plugins/specx/board/package.json`, `plugins/specx/board/package-lock.json`, `plugins/specx/board/index.js`, `plugins/specx/board/test/render.test.ts`, `plugins/specx/scripts/specx.py`, `.gitignore`
- **Verification:** `npm --prefix plugins/specx/board run typecheck`: exit status 0. `npm --prefix plugins/specx/board test`: exit status 0.

**Steps**

1. Pin Node and TypeScript as in §6.2, with BOARD-D4 answered first.
2. Write the types for a task, with `priority` and `rank`.
3. Draw the lanes and bands of §4 (BOARD-R6 to BOARD-R9).
4. Show the file view message (BOARD-R1, BOARD-R32). Disable moves in that view.
5. Compile to `plugins/specx/board/index.js` and commit it.
6. Make `render` copy `index.js` to `.specx/board/`.
7. Add `plugins/specx/board/node_modules/` to `.gitignore`.

**Done when:** BOARD-AC9 passes, and both verification commands exit with status 0.

### BOARD-T5: Drag, drop, keyboard moves, and the POST

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R10, BOARD-R11, BOARD-R12, BOARD-R13, BOARD-R14, BOARD-R15, BOARD-R16, BOARD-R17, BOARD-R18
- **Depends on:** BOARD-T2, BOARD-T4
- **Files:** `plugins/specx/board/src/interaction.ts`, `plugins/specx/board/src/api.ts`, `plugins/specx/board/src/index.ts`, `plugins/specx/board/test/interaction.test.ts`, `plugins/specx/board/index.js`
- **Verification:** `npm --prefix plugins/specx/board test`: exit status 0

**Steps**

1. Add pointer drag: a ghost card, a band marker, and a drop that computes the band and position p (§6.5).
2. Add the keyboard moves of BOARD-R17 and BOARD-R18.
3. Send the POST of §6.3 and handle each error. Return the card on any error (BOARD-R16).
4. Recompile `index.js`.

**Done when:** the unit tests for the position and band rules pass.

### BOARD-T6: Unit tests and checks for the page code

- **Type:** chore
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R30, BOARD-R31
- **Depends on:** BOARD-T5
- **Files:** `plugins/specx/board/package.json`, `plugins/specx/board/test/links.test.ts`, `plugins/specx/board/test/text.test.ts`
- **Verification:** `npm --prefix plugins/specx/board test` and the grep check of §6.9: both exit with the expected status

**Steps**

1. Add unit tests for the PR link check (BOARD-R31).
2. Add a test that builds every text with `textContent` (BOARD-R30).
3. Add the `typecheck` and `test` scripts to `package.json`.

**Done when:** the grep check in §6.9 finds nothing in `plugins/specx/board/src`.

### BOARD-T7: End-to-end tests with Playwright

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-AC1, BOARD-AC2, BOARD-AC3, BOARD-AC4, BOARD-AC5, BOARD-AC9
- **Depends on:** BOARD-T6
- **Files:** `plugins/specx/board/playwright.config.ts`, `plugins/specx/board/e2e/board.spec.ts`, `plugins/specx/board/package.json`
- **Verification:** `npm --prefix plugins/specx/board run e2e`: exit status 0

**Steps**

1. Pin `@playwright/test` as set by BOARD-D4.
2. Write one test for each criterion in the Covers list. Each test creates and removes its own project folder (§6.9).
3. Use role-based locators and web-first assertions, as the Playwright best-practice guide recommends.

**Done when:** all six criteria pass in one run.

### BOARD-T8: CI checks, release 2.6.0, and documentation

- **Type:** chore
- **Milestone:** BOARD-M1
- **Covers:** None: the gates come from ROOT-D76 and ROOT-D77, not from a requirement.
- **Depends on:** BOARD-T7
- **Files:** `.github/workflows/ci.yml`, `plugins/specx/skills/board/SKILL.md`, `README.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Verification:** the CI workflow runs the four gates of §6.10 on a pull request, and each passes

**Steps**

1. Add a job that installs Node 24 and runs the typecheck, the TypeScript unit tests, and the end-to-end test (§6.10).
2. Keep the existing Python job. Mark each job as blocking (ROOT-D77).
3. Update the board skill and the README: priority, drag, and the server.
4. Set the plugin version to 2.6.0.

**Done when:** BOARD-M1 done-when holds.

### BOARD-T9: Read tasks.json in the single page

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R1, BOARD-R25, BOARD-R32, BOARD-AC9, BOARD-AC10
- **Depends on:** BOARD-T8
- **Files:** `plugins/specx/board/src/index.ts`, `plugins/specx/board/src/types.ts`, `plugins/specx/board/index.js`, `plugins/specx/board/e2e/board.spec.ts`, `plugins/specx/scripts/specx.py`, `plugins/specx/scripts/test_specx.py`, `plugins/specx/skills/board/SKILL.md`, `plugins/specx/skills/specx/SKILL.md`, `README.md`, `plugins/specx/.claude-plugin/plugin.json`, `plugins/specx/rules/RULES.md`, `.specx/RULES.md`, `CLAUDE.md`, `AGENTS.md`, `.specx/task-board/spec.md`
- **Verification:** `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'`: exit status 0. `npm --prefix plugins/specx/board test`: exit status 0. `npm --prefix plugins/specx/board run e2e`: exit status 0.

**Steps**

1. Read `tasks.json` with `fetch` in the page. Remove the script-tag load and `window.SPECX_BOARD`.
2. Serve `tasks.json` from the board folder. Remove `tasks.js` from `render` and from the routes.
3. Show the file view message (BOARD-R1). Show the load message (BOARD-R32) when the fetch fails.
4. Update the tests, the e2e test for BOARD-AC9, the docs, and the version (2.7.0).

**Done when:** BOARD-AC9 and BOARD-AC10 pass, and the three commands in Verification exit with status 0.

### BOARD-T10: Make the board a single page the user opens

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R1, BOARD-R10 to BOARD-R16, BOARD-AC1 to BOARD-AC8
- **Depends on:** BOARD-T9
- **Files:** `plugins/specx/board/index.html`, `plugins/specx/board/src/index.ts`, `plugins/specx/board/src/render.ts`, `plugins/specx/board/src/types.ts`, `plugins/specx/board/index.js`, `plugins/specx/board/test/`, `plugins/specx/board/e2e/board.spec.ts`, `plugins/specx/scripts/specx.py`, `plugins/specx/scripts/test_specx.py`, `plugins/specx/skills/board/SKILL.md`, `plugins/specx/skills/specx/SKILL.md`, `README.md`, `plugins/specx/.claude-plugin/plugin.json`, `plugins/specx/rules/RULES.md`, `.specx/RULES.md`, `CLAUDE.md`, `AGENTS.md`, `.specx/task-board/spec.md`
- **Verification:** `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'`: exit status 0. `npm --prefix plugins/specx/board test`: exit status 0. `npm --prefix plugins/specx/board run e2e`: exit status 0.

**Steps**

1. Remove the server, the move code, and the board subcommand from `specx.py`.
2. Make `render` write `.specx/board/index.html` with the data inside it (BOARD-R12, BOARD-R15).
3. Make the page read its data element, and remove the move code from the page.
4. Update the tests, the e2e tests, the docs, and the version (2.8.0).

**Done when:** BOARD-AC1 to BOARD-AC8 and BOARD-AC11 pass, and the three commands in Verification exit with status 0.


## 12. Assumptions

Assumptions made for version 5. Each one is an implementation detail, and you can change it.

1. The page code is in one file, `index.js`, and the template puts it inline in `index.html`. Reason: the user asked for a page that opens like an artifact, with no other file (BOARD-D13).
2. The page has no move. Changes go through `specx.py task set`. Reason: BOARD-D13 asks for a view only.
3. The shared move code in `specx.py` is removed with the server, including its tests. Reason: no code path uses it. This removes approved tests. The removal needs your approval with this spec.
4. The content security policy allows inline script and style. Reason: the page is one file (§6.8).
5. A page from version 2.7 or earlier shows nothing new until `render` runs again (§6.13).

Not checked: the ASVS 5.0 requirement IDs (§6.8).

## 13. Change log

| Version | Date | Change | Approved by |
|---|---|---|---|
| 1 | 2026-12-04 | Created from ROOT-D60 to ROOT-D78 and the BOARD-M1 milestone | — |
| 1 | 2026-12-04 | Approved. BOARD-D1 to BOARD-D5 answered by delegation ("You decide"). | user, "approve" |
| 3 | 2026-12-04 | Queue placement: append to the To do band (BOARD-D9) | user, "Go with option A" |
| 4 | 2026-12-05 | Page reads `tasks.json` with fetch; file view shows a message; moves stay on the server; the code of PR #42 is replaced (BOARD-D10 to BOARD-D12, BOARD-T9) | user, "Keep moves through the server", "Load .specx/tasks.json directly", "Replace it in a new PR" |
| 2 | 2026-12-04 | BOARD-T1 gaps closed: validation messages, unranked duplicates, "Nothing to change" text (BOARD-D6 to BOARD-D8) | user, "Use the proposed wording", "No, only ranked tasks can clash", "Leave it as is" |
| 5 | 2026-12-05 | The board is one page the user opens, with no server. Moves are withdrawn. Supersedes BOARD-D10 and BOARD-D11 (BOARD-D13, BOARD-T10) | user, "I dont want a server for the board" |
