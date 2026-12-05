---
id: BOARD
title: Task board
status: approved
version: 4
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
- A local server that saves a move from the board.
- A rule that moves a draft task with an approved spec into To do.
- Unit, integration, and end-to-end tests, and three CI checks.

**Out of scope:**

- Moving a task to any other status from the board (ROOT-D63).
- A hosted or multi-user board.
- Editing a spec from the board.

## 2. Context chain

Inherits everything in [spec.md](../spec.md).

**Overrides:** None.

The parent decisions that apply here are ROOT-D60 (TypeScript), ROOT-D62 (priority levels), ROOT-D65 (ASVS 5.0, level 1), ROOT-D66 (port 8787), ROOT-D67 (test levels), ROOT-D68 (default priority), ROOT-D69 (priority bands), ROOT-D70 (integer rank), ROOT-D71 (origin check), ROOT-D72 (Python server), ROOT-D73 (TypeScript 6.0.3 exact), ROOT-D74 (npm), ROOT-D75 (Playwright), ROOT-D76 (CI on every pull request), ROOT-D77 (blocking failures), and ROOT-D78 (Node 24 LTS).

## 3. Current state

Observed at `77d795c` (origin `main`).

- `plugins/specx/board/index.html` is one page with no build step. It reads `tasks.js`, draws a build bar, and draws six lanes. Its refresh runs every 3 seconds (`index.html:116` sets `REFRESH_MS`, `:241` starts the loop). It builds every text with `textContent`.
- `plugins/specx/scripts/specx.py:23` defines `STATUSES`. Line `:24` defines `TYPES`.
- `specx.py:120` `read_tasks` reads `tasks.json`. Line `:143` `problems` lists validation errors.
- `specx.py:243` `cmd_task_set` changes one task under the lock `.specx/.tasks.lock`, validates the list, writes it atomically, and calls `render`.
- `specx.py:277` `render` copies `index.html` to `.specx/board/` and writes `tasks.js` as `window.SPECX_BOARD = {...};`.
- `specx.py:309` to `:315` define the `task set` options `--status`, `--agent`, `--branch`, `--pr`, and `--note`. No priority or rank option exists.
- `.specx/tasks.json` has 29 tasks, and no task has a `priority` or `rank` field.
- `plugins/specx/scripts/test_specx.py` has 24 tests. `test_render_copies_the_board_page` checks the page copy.
- `.github/workflows/ci.yml:23` runs the Python unit tests. No TypeScript, npm, or browser test exists.
- `plugins/specx/.claude-plugin/plugin.json` has version 2.5.0.

## 4. Requirements

| ID | Type | Requirement | Source |
|---|---|---|---|
| BOARD-R1 | Functional | WHEN the board page opens from a file, THE SYSTEM SHALL show no task and show a message that names `specx.py board`. | ROOT-D61, BOARD-D11 |
| BOARD-R2 | Functional | THE SYSTEM SHALL store the `priority` of a task as one of `urgent`, `high`, `medium`, or `low`. | ROOT-D62 |
| BOARD-R3 | Functional | IF a task has no `priority`, THEN THE SYSTEM SHALL treat its priority as `medium`. | ROOT-D68 |
| BOARD-R4 | Functional | THE SYSTEM SHALL store `rank` as a whole number from 1, unique within each status and priority band. | ROOT-D70 |
| BOARD-R5 | Functional | IF a task has no `rank`, THEN THE SYSTEM SHALL show it after the ranked tasks of its band, in `tasks.json` order. | Agent choice, confirmed by BOARD-D3 |
| BOARD-R6 | Functional | THE SYSTEM SHALL show one lane per status from draft to done, and one collapsed lane for cancelled tasks at the end. | Defaults sheet, accepted 2026-12-04 |
| BOARD-R7 | Functional | THE SYSTEM SHALL show each status lane with four priority bands, in the order urgent, high, medium, and low. | ROOT-D69 |
| BOARD-R8 | Functional | THE SYSTEM SHALL order the cards of a band by rank, from 1 upward. | ROOT-D70 |
| BOARD-R9 | Functional | THE SYSTEM SHALL order the cards of the done lane by `updated`, newest first. | Defaults sheet, accepted 2026-12-04 |
| BOARD-R10 | Functional | WHEN the user drops a card into another band of its lane, THE SYSTEM SHALL set the card's priority to that band's priority. | ROOT-D69 |
| BOARD-R11 | Functional | WHEN the user drops a card inside a band, THE SYSTEM SHALL set the card's rank to the drop position and renumber the band. | ROOT-D70 |
| BOARD-R12 | Functional | WHEN the user drops a draft card with an approved spec into the To do lane, THE SYSTEM SHALL set its status to `todo` through the `task set` logic. | ROOT-D64 |
| BOARD-R13 | Functional | IF the user drops a card into a different lane, except the case in BOARD-R12, THEN THE SYSTEM SHALL refuse the move and show the message in BOARD-R14. | ROOT-D63 |
| BOARD-R14 | Functional | IF a move changes a status other than as BOARD-R12 allows, THEN THE SYSTEM SHALL show "Status changes use the command line." | ROOT-D63 |
| BOARD-R15 | Functional | IF the user drags a card that is in the done or cancelled lane, THEN THE SYSTEM SHALL refuse the move and show "Done and cancelled tasks do not move." | Agent choice, confirmed by BOARD-D3 |
| BOARD-R16 | Functional | IF the server refuses a move, THEN THE SYSTEM SHALL return the card to its old place and show the server's message. | Agent choice, confirmed by BOARD-D3 |
| BOARD-R17 | Functional | WHEN a card has focus and the user presses Alt+Up or Alt+Down, THE SYSTEM SHALL move the card one place up or down in its band. | Agent choice, confirmed by BOARD-D3 |
| BOARD-R18 | Functional | WHEN a card has focus and the user presses Alt+Left or Alt+Right, THE SYSTEM SHALL move the card to the band above or below in its lane. | Agent choice, confirmed by BOARD-D3 |
| BOARD-R19 | Security | WHEN the user runs `specx.py board`, THE SYSTEM SHALL listen on `127.0.0.1` port 8787 only. | ROOT-D66, ROOT-D72 |
| BOARD-R20 | Functional | IF port 8787 is in use, THEN THE SYSTEM SHALL exit with status 1 and print "Port 8787 is in use. Stop the other process and run again." | ROOT-D66 |
| BOARD-R21 | Security | IF a request has an `Origin` header other than `http://localhost:8787` or `http://127.0.0.1:8787`, or no `Origin` header on a POST, THEN THE SYSTEM SHALL return HTTP 403. | ROOT-D71 |
| BOARD-R22 | Security | IF a request has a `Host` header other than `localhost:8787` or `127.0.0.1:8787`, THEN THE SYSTEM SHALL return HTTP 403. | ROOT-D71 |
| BOARD-R23 | Security | IF a request body is larger than 4096 bytes, THEN THE SYSTEM SHALL return HTTP 413. | Agent choice, confirmed by BOARD-D3 |
| BOARD-R24 | Security | IF a POST request has a `Content-Type` other than `application/json`, THEN THE SYSTEM SHALL return HTTP 415. | Agent choice, confirmed by BOARD-D3 |
| BOARD-R25 | Security | THE SYSTEM SHALL serve only `index.html`, `index.js`, and `tasks.json` from the board folder, and return HTTP 404 for any other path. | ASVS 5.0 level 1, see §6.8, BOARD-D11 |
| BOARD-R26 | Security | THE SYSTEM SHALL send `Content-Security-Policy`, `X-Content-Type-Options: nosniff`, and `Cross-Origin-Resource-Policy: same-origin` on every response. | ASVS 5.0 level 1, see §6.8 |
| BOARD-R27 | Functional | WHEN a move succeeds, THE SYSTEM SHALL write it under the task lock, validate `tasks.json`, render the board, and add one log entry per changed field. | ROOT-D61 |
| BOARD-R28 | Functional | IF a move would make `tasks.json` invalid, THEN THE SYSTEM SHALL refuse it, return HTTP 409, and change no file. | Agent choice, confirmed by BOARD-D3 |
| BOARD-R29 | Security | IF an unexpected error occurs, THEN THE SYSTEM SHALL return HTTP 500 with a generic message and write the traceback to stderr only. | ASVS 5.0 level 1, see §6.8 |
| BOARD-R30 | Security | THE SYSTEM SHALL build every board text with `textContent`, and SHALL NOT use `innerHTML` in the page code. | Current code, `index.html` |
| BOARD-R31 | Security | THE SYSTEM SHALL render a PR value as a link only when it starts with `https://` or `http://`. | Current code, `index.html` |
| BOARD-R32 | Functional | IF the board page cannot load `tasks.json`, THEN THE SYSTEM SHALL show a message that names `specx.py board`. | ROOT-D61, BOARD-D11 |
| BOARD-R33 | Accessibility | THE SYSTEM SHALL show a visible focus ring on each focused card. | Agent choice, confirmed by BOARD-D3 |

## 5. Acceptance criteria

**BOARD-AC1** (proves BOARD-R10, BOARD-R11, BOARD-R27) · e2e

- Given the server runs on port 8787 with `BOARD-T1` at `medium` rank 1 and `BOARD-T2` at `medium` rank 2
- When the user drags `BOARD-T2` into the `urgent` band of the same lane
- Then `tasks.json` shows `BOARD-T2` as `urgent` rank 1 and `BOARD-T1` as `medium` rank 1

**BOARD-AC2** (proves BOARD-R12, BOARD-R14) · e2e

- Given `BOARD-T3` is a draft task whose spec status is `approved`
- When the user drags `BOARD-T3` into the To do lane
- Then `tasks.json` shows `BOARD-T3` as `todo`, and the log holds the entry `status: draft -> todo (board)`

**BOARD-AC3** (proves BOARD-R12) · e2e

- Given `BOARD-T4` is a draft task whose spec status is `draft`
- When the user drags `BOARD-T4` into the To do lane
- Then the card returns to the draft lane, the page shows "Only a draft task with an approved spec can move to To do.", and `tasks.json` still shows `BOARD-T4` as `draft`

**BOARD-AC4** (proves BOARD-R13, BOARD-R14) · e2e

- Given `BOARD-T5` is `in-progress`
- When the user drags `BOARD-T5` into the draft lane
- Then the card returns, the page shows "Status changes use the command line.", and `tasks.json` still shows `BOARD-T5` as `in-progress`

**BOARD-AC5** (proves BOARD-R17) · e2e

- Given the card `BOARD-T1` has focus in the `medium` band with rank 2
- When the user presses Alt+Up
- Then `BOARD-T1` has rank 1 in the `medium` band, and the other card has rank 2

**BOARD-AC6** (proves BOARD-R21) · integration

- Given a valid move body for `BOARD-T1`
- When a POST arrives with `Origin: http://evil.example`
- Then the response is HTTP 403, and the SHA-256 of `tasks.json` is unchanged

**BOARD-AC7** (proves BOARD-R23, BOARD-R24) · integration

- Given a body of 4097 bytes with `Content-Type: application/json`
- When the POST arrives
- Then the response is HTTP 413
- And a 10-byte body with `Content-Type: text/plain` returns HTTP 415

**BOARD-AC8** (proves BOARD-R19, BOARD-R20) · integration

- Given the server is running on port 8787
- When a second `specx.py board` starts
- Then it exits with status 1 and prints "Port 8787 is in use. Stop the other process and run again."

**BOARD-AC9** (proves BOARD-R1, BOARD-R32) · e2e

- Given the board folder exists with no server running
- When the user opens `index.html` from a `file://` address
- Then the page shows no task, and shows "Start the board with `specx.py board` and open http://localhost:8787/ to see the tasks."

**BOARD-AC10** (proves BOARD-R25, BOARD-R26) · integration

- Given the server runs
- When a GET request arrives for `/tasks.js`, then for `/../tasks.json`, then for `/tasks.json`, then for `/`
- Then the first two return HTTP 404 with code `not_found`, `/tasks.json` returns HTTP 200 with the task list as JSON, and `/` returns HTTP 200 with the three headers in BOARD-R26

**BOARD-AC11** (proves BOARD-R2, BOARD-R3, BOARD-R4, BOARD-R28) · unit

- Given a `tasks.json` where one task has priority `critical`, another has rank 0, and two tasks in the same band have rank 1
- When `validate` runs
- Then it reports three problems, one for each defect

**BOARD-AC12** (proves BOARD-R8, BOARD-R10, BOARD-R11) · unit

- Given a `medium` band with ranks 1, 2, and 3
- When a card from the `low` band is moved into the `medium` band at position 2
- Then the `medium` band has the moved card at rank 2, the old second card at rank 3, and the `low` band is renumbered from 1

## 6. Design

### 6.1 Architecture

```mermaid
flowchart LR
  P[Board page, TypeScript] -- POST move --> S[specx.py board, 127.0.0.1:8787]
  S -- lock, validate, write --> T[(.specx/tasks.json)]
  S -- render --> J[.specx/board/tasks.json]
  P -- reads on refresh --> J
```

- The page does not write any file. It sends a move to the server.
- The server holds the same lock as `task set`. It is the only writer of `tasks.json` while it runs.
- The server writes `tasks.json` after each change. The page reads it with `fetch` on its 3-second refresh (BOARD-D11).

### 6.2 Technology

| Need | Choice | Version | Decision |
|---|---|---|---|
| Board language | TypeScript, no framework, compiled by `tsc` | 6.0.3, exact | ROOT-D60, ROOT-D73 |
| Board output | `plugins/specx/board/index.js`, committed | Not applicable | ROOT-D60 |
| Package manager | npm, `package-lock.json` committed | The npm of Node 24 | ROOT-D74 |
| Build and test runtime | Node.js | 24 LTS, patch set by BOARD-D4 | ROOT-D78 |
| Local server | Python standard library `http.server` in `specx.py` | The Python the plugin already uses | ROOT-D72 |
| Unit tests, page code | Node built-in test runner, `node --test` | With Node 24 | ROOT-D67 |
| Unit tests, server | Python `unittest` | The Python the plugin already uses | ROOT-D67 |
| End-to-end test | `@playwright/test`, pinned | Set by BOARD-D4 | ROOT-D75 |

### 6.3 Interfaces

**CLI**

- Command: `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . board`
- Starts the server on `127.0.0.1:8787`. Prints `Board: http://localhost:8787/`. Stops on Ctrl+C with status 0.
- Exit status 1 when port 8787 is in use. Message: "Port 8787 is in use. Stop the other process and run again."

**CLI, `task set`, new options**

- `--priority <urgent|high|medium|low>`. Error: "priority must be one of: urgent, high, medium, low."
- `--rank <n>`, a whole number from 1. Error: "rank must be a whole number from 1."

**HTTP routes**

| Method and path | Response |
|---|---|
| GET `/` | 200, `index.html` |
| GET `/index.js` | 200, `index.js` as `application/javascript` |
| GET `/tasks.json` | 200, `tasks.json` as `application/json`, the task list |
| POST `/api/tasks/<id>/move` | 200 with `{"task": <task object>}` |
| any other path | 404, code `not_found`, message "Not found." |
| any method other than GET or POST | 405, code `method_not_allowed`, message "Use GET or POST." |

**POST body, JSON.** Send one of these two forms:

- Band move: `{"priority": "<level>", "rank": <n>}`
- Queue move: `{"status": "todo"}`

Any other field set returns 400 `invalid_input` with the message "Send priority and rank, or status todo."

**Error catalog**

| HTTP | Code | Message | Condition |
|---|---|---|---|
| 400 | `invalid_input` | "Send priority and rank, or status todo." | The body does not match a form above. |
| 400 | `invalid_input` | "priority must be one of: urgent, high, medium, low." | The priority is not a listed level. |
| 400 | `invalid_input` | "rank must be a whole number from 1." | The rank is not an integer of 1 or more. |
| 400 | `invalid_input` | "rank is out of range." | The rank is more than one above the band size, or the band is the same and the rank is above its size. |
| 400 | `invalid_input` | "The request is not valid JSON." | The body cannot be parsed. |
| 403 | `forbidden_origin` | "Requests must come from the board page." | BOARD-R21 or BOARD-R22 applies. |
| 404 | `unknown_task` | "Task <id> is not in tasks.json." | The ID is not in the list. |
| 404 | `not_found` | "Not found." | The path is not a route in §6.3. |
| 405 | `method_not_allowed` | "Use GET or POST." | Another method. |
| 409 | `move_refused` | "Done and cancelled tasks do not move." | The task is in the done or cancelled lane. |
| 409 | `move_refused` | "Status changes use the command line." | A status change other than BOARD-R12. |
| 409 | `move_refused` | "Only a draft task with an approved spec can move to To do." | The spec is not approved, or the status is not draft. |
| 409 | `move_refused` | "The move would make tasks.json invalid: <problem>." | Validation fails after the change. |
| 413 | `body_too_large` | "The request is larger than 4096 bytes." | BOARD-R23. |
| 415 | `unsupported_media_type` | "Send the request as application/json." | BOARD-R24. |
| 500 | `internal_error` | "The board could not save the change." | Any unexpected error. |

### 6.4 Data model

**Fields added to each task in `tasks.json`**

| Field | Type | Nullable | Default | Rule |
|---|---|---|---|---|
| `priority` | string | No, when stored | `medium` when absent | One of `urgent`, `high`, `medium`, `low`. |
| `rank` | integer | Yes, absent before the first move | None | A whole number from 1. Unique within (`status`, `priority`). |

**Validation rules added to `problems`**

- A `priority` outside the four levels is a problem.
- A `rank` that is not an integer of 1 or more is a problem.
- Two tasks with the same `status`, `priority`, and `rank` is a problem. The message names both IDs (BOARD-D7: only ranked tasks count).
- The three messages are: "<ID> has an unknown priority.", "<ID> has an invalid rank.", and "<ID> and <ID> have the same rank in <status>/<priority>." (BOARD-D6).
- The `task set` message "Nothing to change" keeps its current text (BOARD-D8).

**Migration.** No data migration. Old tasks stay valid, because `priority` and `rank` are optional. Rollback: remove the two fields from the tasks that have them.

**Renumbering algorithm.** A move of task X to band B at position p runs these steps under the lock.

1. Remove X from its old band O. Renumber the remaining tasks of O from 1, in rank order. A task with no rank comes after the ranked tasks, in `tasks.json` order.
2. Build the list L of the tasks in B, without X, in rank order, unranked last in file order.
3. Check p is from 1 to len(L) + 1. If not, refuse with "rank is out of range." (400)
4. Insert X at index p - 1 of L. Assign ranks 1 to len(L) + 1 in list order to all tasks of L and X.
5. Set X's `priority` to B's priority. Set X's `updated` to the current UTC time.

**Queue move (BOARD-D9).** When X moves to To do, X keeps its priority. X is appended to the end of the To do band for that priority, with rank = (number of tasks in that band) + 1. The draft band then renumbers from 1 in rank order, as in step 1.

A repeated move with the same values changes nothing and writes no log entry. This makes each POST idempotent.

### 6.5 Flows

**Drag inside a lane**

1. The user presses a card and moves it. The page shows a ghost card and marks the band under the pointer.
2. The user drops the card. The page computes the target band and the position p.
3. The page shows the card in its new place.
4. The page sends the POST. On 200, the page keeps the card. On any error, the page returns the card to its old place and shows the message from the error catalog (BOARD-R16).
5. The server runs the renumbering algorithm (§6.4) and writes the file, then renders `tasks.js`. The next refresh shows the stored state.

**Queue move** (BOARD-R12)

1. The user drops a draft card into the To do lane.
2. The page sends `{"status": "todo"}`.
3. The server checks the status is `draft` and the task's spec file has `status: approved` in its frontmatter. If either check fails, it returns 409.
4. The server sets the status through the `task set` logic, which validates, writes, and renders.

**File view** (BOARD-R1)

1. The user opens `index.html` from a `file://` address.
2. The page does not fetch `tasks.json`, because the browser does not allow it from a file.
3. The page shows "Start the board with `specx.py board` and open http://localhost:8787/ to see the tasks."

### 6.6 Error handling and resilience

| Failure | Detection | What the user sees | What is logged | Recovery |
|---|---|---|---|---|
| Server is not running | POST fails with a network error | The card returns. "Could not reach the board server. Run `specx.py board`." | Nothing on the server | The user starts the server and drags again. |
| Port 8787 is in use | Bind fails at start | The start message in §6.3 | The message on stderr | The user stops the other process. |
| `tasks.json` is invalid | Validation before the write fails | The card returns with the 409 message | The problem on stderr | The user fixes the file, then drags again. |
| Lock is held by another process | `flock` waits | The request waits. No timeout is set. | Nothing | Not applicable. |
| Unexpected error | Caught at the top of the handler | The card returns with "The board could not save the change." | Traceback on stderr only | The user reads stderr and reports it. |

The page does not retry a POST. A repeated POST is safe, because of the idempotency rule in §6.4.

### 6.7 Configuration

| Name | Type | Default | Effect |
|---|---|---|---|
| Board port | integer | 8787 | Fixed in `specx.py` as `BOARD_PORT`. Not configurable, ROOT-D66. |
| Allowed origins | list | `http://localhost:8787`, `http://127.0.0.1:8787` | Fixed in `specx.py`. ROOT-D71. |
| Maximum body size | integer, bytes | 4096 | Fixed in `specx.py`. |

No environment variable is read.

### 6.8 Security

**Standard.** OWASP ASVS 5.0, level 1 (ROOT-D65). Each check below maps to one ASVS 5.0 level 1 requirement ID. The executor copies each ID from the ASVS 5.0 requirement list before the review. The ID list is not in this spec, because it was not checked online in this release.

**Threat model**

| Category | Threat | Mitigation | Proof |
|---|---|---|---|
| Spoofing | A page on another site writes a move | Origin check on POST (BOARD-R21) | BOARD-AC6 |
| Spoofing | DNS rebinding makes another host reach the server | Host check on every request (BOARD-R22) | Integration test, Host header `evil.example:8787` returns 403 |
| Tampering | A malformed body changes `tasks.json` | Strict body forms (§6.3), validation before write (BOARD-R28) | BOARD-AC11, unit tests of the body forms |
| Tampering | Two writers change the file at once | Shared lock with `task set` (BOARD-R27) | Integration test, two POSTs in turn leave valid JSON |
| Repudiation | A move leaves no record | One log entry per changed field (BOARD-R27) | Unit test of the log entries |
| Information disclosure | A page on another site reads task titles through a script tag or a fetch | `Cross-Origin-Resource-Policy: same-origin` on every response (BOARD-R26) | Integration test, header present on `/tasks.json` |
| Information disclosure | Traceback or path shown to the user | Generic 500 message (BOARD-R29) | Integration test, forced error returns the generic message |
| Denial of service | A huge body fills memory | 4096-byte limit (BOARD-R23) | BOARD-AC7 |
| Elevation of privilege | The server changes a status it should not | Only draft to todo with approved spec (BOARD-R12, BOARD-R14) | BOARD-AC2, BOARD-AC3, BOARD-AC4 |
| Cross-site scripting | Task text runs as code | `textContent` only, no `innerHTML` (BOARD-R30), CSP (BOARD-R26) | Typecheck and the grep check in §6.9 |
| Unsafe link | A PR value starts a `javascript:` link | `https://` or `http://` only (BOARD-R31) | Unit test of the link check |

**Permission table**

| Actor | Read `tasks.js` | Change priority or rank | Change status to `todo` | Change any other status | Write a spec |
|---|---|---|---|---|---|
| Board page, from an allowed origin | Yes | Yes, in draft, todo, in-progress, blocked, and in-review | Only a draft task with an approved spec | No | No |
| Any other page | No (BOARD-R26, BOARD-R21) | No | No | No | No |
| Any local process | Yes, from the file | No, through the board | No, through the board | No, through the board | No, through the board |

The server never writes a spec file.

**Input validation.** Each POST body is checked at the server (§6.3). The page checks the same rules before it sends a request, as a convenience only.

**Secrets.** The board reads no secret. Logs show task IDs, field names, and values of `priority`, `rank`, and `status`. Logs never show a request body.

**Logs of a denied request.** The server writes one stderr line per denied request: the method, the path, and the `Origin` value, cut to 200 characters with line breaks removed.

### 6.9 Testing strategy

| Level | Scope | Tool and command | Proves |
|---|---|---|---|
| Unit, Python | Validation rules, renumbering, the queue rule, `task set` options | `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'` | BOARD-R2, BOARD-R3, BOARD-R4, BOARD-R8, BOARD-R10 to BOARD-R12, BOARD-R28 |
| Integration, Python | HTTP routes, headers, Origin and Host checks, limits, port in use | Same command, server test class | BOARD-R19 to BOARD-R26, BOARD-R29 |
| Unit, TypeScript | Band and rank order, link check, text building | `npm --prefix plugins/specx/board test` (runs `node --test`) | BOARD-R6 to BOARD-R9, BOARD-R31 |
| Typecheck | All page code | `npm --prefix plugins/specx/board run typecheck` (runs `tsc --noEmit -p plugins/specx/board`) | BOARD-R30 |
| End-to-end | Drag, keyboard, queue rule, refusal, file view | `npm --prefix plugins/specx/board run e2e` (runs `playwright test`) | BOARD-AC1 to BOARD-AC5, BOARD-AC9 |

**Fixtures and cleanup.** Each test creates its own temporary project folder. It writes `.specx/tasks.json` and the specs it needs, and runs `scaffold` in that folder. The test removes the folder at the end. Server tests and end-to-end tests use port 8787, one at a time. Each test stops its server before the next test starts.

**Commands and expected results.** Each command exits with status 0 when all its tests pass.

**Security checks**

- The grep check: `grep -rn "innerHTML" plugins/specx/board/src` must find nothing, and exit with status 1.
- The CSP and the three headers: the integration test in §6.9.
- Dependency audit and secret scan: not approved. See BOARD-D2. Listed as "Not checked" until then.

### 6.10 Quality gates

| Gate | Criterion or threshold | Exact command | Run point | Failure policy | Decision |
|---|---|---|---|---|---|
| Typecheck | Zero TypeScript errors | `npm --prefix plugins/specx/board run typecheck` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| Unit tests, Python | All tests pass | `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| Unit tests, TypeScript | All tests pass | `npm --prefix plugins/specx/board test` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| End-to-end | All tests pass | `npm --prefix plugins/specx/board run e2e` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |

The flaky-test policy is not set. Until it is, a test that fails once blocks the pull request, as the other gates do.

### 6.11 Observability

- The server writes one stdout line per request: the method, the path, the status code, and the task ID when there is one.
- The server writes one stderr line per denied request, as in §6.8.
- The server writes the traceback of an unexpected error to stderr only.

### 6.12 Performance and limits

None: no performance target is approved. BOARD-D5 asks for one.

### 6.13 Migration and rollout

1. Release the board with the version set in BOARD-T8 (2.6.0).
2. Existing projects need no migration.
3. Rollback: install the previous plugin version. Older versions may ignore the new fields. Not checked: whether older `validate` ignores unknown task fields.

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

### BOARD-D10: Moves through the server

- **Status:** answered (2026-12-05)
- **Question:** Should the page keep drag and keyboard moves through the server, or become read-only?
- **Options:**
  1. Read-only. The page only shows `tasks.json`. Changes go through `specx.py task set` or an agent.
  2. Keep moves through the server. `specx.py board` runs on 127.0.0.1:8787, as in BOARD-T3.
- **Answer:** "Keep moves through the server" (user, 2026-12-05). Selected: option 2.
- **Affects:** BOARD-R13 to BOARD-R24, §6.3, §6.5

### BOARD-D11: Where the page reads its data

- **Status:** answered (2026-12-05)
- **Question:** Should the page read `tasks.json` directly, or should the JSON be built into one file?
- **Options:**
  1. Load `.specx/tasks.json` directly. The page fetches a JSON file next to it, as a built artifact reads its data. Serve it through `specx.py board`.
  2. Embed the JSON in the built file. A build step writes the data into one HTML file. It opens from `file://`, but it must be rebuilt after each change.
- **Answer:** "Load .specx/tasks.json directly" (user, 2026-12-05). Selected: option 1. The user's request was: "The board should be created similar to how artifacts are created a typescript single page which just reads from json, dont using specx directly build it". Consequence: a page opened from a file cannot read the tasks (BOARD-R1).
- **Affects:** BOARD-R1, BOARD-R25, BOARD-R32, BOARD-AC9, BOARD-AC10, §6.1, §6.3, §6.5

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

## 12. Assumptions

Assumptions made while building BOARD-T1 to BOARD-T8. Each one is an implementation detail, and you can change it.

1. A board move adds the marker ` (board)` to every log entry it writes, not only to the status entry (BOARD-AC2). Reason: AC2 shows the marker on a status entry, and one rule keeps all board entries the same.
2. Alt+Left and Alt+Right keep the card's old position in the new band, or add it at the end when the band is shorter. Reason: the spec does not set the rank for a band change by key.
3. A move that changes nothing returns the task and writes no file (section 6.4). Reason: the same rule applies to the server and to `task set`.
4. A refused move returns a JSON body with `error.code` and `error.message`. Reason: section 6.3 gives the codes and messages but not the body shape.
5. The server answers a request with an unknown or missing Host with 403 `forbidden_origin`. Reason: BOARD-R22 names the Host check but not the code.
6. The page script is one file, `index.js`, built by `tsc` with `outFile`. TypeScript 6.0.3 needs `ignoreDeprecations: "6.0"` for this option. `outFile` is removed in TypeScript 7, so a later upgrade must change the build.
7. The page uses `@types/node` 24.19.4 for the `node:test` types, and `typescript` 6.0.3 and `@playwright/test` 1.65.2, both exact. `@types/node` is a new package that the spec does not list. Reason: the unit tests need Node types to compile. Listed here for your review under BOARD-D4.
8. The CI job uses Node 24.23.0, the newest 24 patch on build day (BOARD-D4).
9. The content security policy is `default-src 'none'` with `script-src 'self'`, and `style-src 'self' 'unsafe-inline'`, because the page styles are inline. Reason: BOARD-R26 names the header but not its value.
10. The CI job runs `npm audit --audit-level=high` as a blocking step (BOARD-D2). Section 6.10 lists four gates and does not list this one. Reason: BOARD-D2 answers the audit gate, and section 6.9 cites it.
11. The `test-build` folder and `node_modules` are ignored by git (BOARD-T4 step 7 names `node_modules` only).
12. The cancelled lane is a collapsed `details` element after the six lanes. Reason: BOARD-R6 says one collapsed lane at the end.
13. The ASVS 5.0 requirement IDs in section 6.8 are not listed. Reason: section 6.8 says the executor copies them before review, and no online check was run in this release. Not checked.
14. The page reads `tasks.json` with `fetch` and a `no-store` cache. Reason: BOARD-D11 says the page reads the JSON directly. A cache would show stale data.
15. A page opened from a file shows a message only, and no task. Reason: a browser does not let `fetch` read a file from disk (BOARD-D11). Consequence: the earlier file view is gone.

Not checked: dependency audit beyond the high and critical gate, secret scan, and the ASVS 5.0 IDs (see item 13).

## 13. Change log

| Version | Date | Change | Approved by |
|---|---|---|---|
| 1 | 2026-12-04 | Created from ROOT-D60 to ROOT-D78 and the BOARD-M1 milestone | — |
| 1 | 2026-12-04 | Approved. BOARD-D1 to BOARD-D5 answered by delegation ("You decide"). | user, "approve" |
| 3 | 2026-12-04 | Queue placement: append to the To do band (BOARD-D9) | user, "Go with option A" |
| 4 | 2026-12-05 | Page reads `tasks.json` with fetch; file view shows a message; moves stay on the server; the code of PR #42 is replaced (BOARD-D10 to BOARD-D12, BOARD-T9) | user, "Keep moves through the server", "Load .specx/tasks.json directly", "Replace it in a new PR" |
| 2 | 2026-12-04 | BOARD-T1 gaps closed: validation messages, unranked duplicates, "Nothing to change" text (BOARD-D6 to BOARD-D8) | user, "Use the proposed wording", "No, only ranked tasks can clash", "Leave it as is" |
