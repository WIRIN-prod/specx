---
id: BOARD
title: Task board
status: draft
version: 15
parent: ROOT
depends_on: []
---

# BOARD: Task board

The phase spec for the SpecX task board. Its decisions are ROOT-D60 to ROOT-D78 in the root spec. Its milestone is BOARD-M1 in the root spec.

## 1. Overview

**Purpose:** The board shows the SpecX task list as a build board. The user sees each task's status, priority, and agent. The user sets the order of work by drag or by keyboard, so an agent picks up the next task.

**In scope:**

- A plain HTML page, `.specx/board/board.html`, copied by the scaffold from `plugins/specx/board/board.html`, with inline CSS and JavaScript. It has no build step and no server (BOARD-D14).
- Status lanes, priority bands, and cards, styled like the itsaplan board.
- Drag and drop, and keyboard moves, for priority and rank.
- Saving by writing `.specx/tasks.json` in the browser, with the File System Access API (BOARD-D14).
- Live updates by reading `.specx/tasks.json` every 2 seconds (BOARD-D14).
- Priority and rank fields in `tasks.json`, with validation.
- End-to-end tests with Playwright, and CI checks.

**Out of scope:**

- A server of any kind (BOARD-D13, BOARD-D14).
- Saving in a browser without the File System Access API. Those browsers show the board read only.
- A hosted or multi-user board.
- Editing a spec from the board.
- Changing a task status from the board, except a draft task that moves to To do (BOARD-R19, BOARD-D15).

## 2. Context chain

Inherits everything in [spec.md](../spec.md).

**Overrides:** None.

The parent decisions that apply here are ROOT-D62 (priority levels), ROOT-D65 (ASVS 5.0, level 1), ROOT-D67 (test levels), ROOT-D68 (default priority), ROOT-D69 (priority bands), ROOT-D70 (integer rank), ROOT-D74 (npm), ROOT-D75 (Playwright), ROOT-D76 (CI on every pull request), and ROOT-D77 (blocking failures).

ROOT-D60 (TypeScript page), ROOT-D66 (port 8787), ROOT-D71 (origin check), ROOT-D72 (Python server), ROOT-D73 (TypeScript version), and ROOT-D78 (Node 24 for the board build) no longer apply to the board (BOARD-D14).

## 3. Current state

Observed at version 6, on branch `specx/board-html`.

- The board is `plugins/specx/board/board.html`. It is one file with inline CSS and JavaScript.
- `specx.py` has no server, no `render` command, and no `task set` command (BOARD-D16). `validate` checks the priority and rank fields.
- `plugins/specx/scripts/test_specx.py` has the Python unit tests. The Playwright end-to-end tests are in `plugins/specx/board/e2e/`.
- The TypeScript sources, the template, and the `tsc` build of version 5 were removed (BOARD-T11).

## 4. Requirements

| ID | Type | Requirement | Source |
|---|---|---|---|
| BOARD-R1 | Functional | WHEN the user chooses the `.specx` folder in the page, THE SYSTEM SHALL show every task in its status lane and priority band. | ROOT-D61, BOARD-D14 |
| BOARD-R2 | Functional | THE SYSTEM SHALL store the `priority` of a task as one of `urgent`, `high`, `medium`, or `low`. | ROOT-D62 |
| BOARD-R3 | Functional | IF a task has no `priority`, THEN THE SYSTEM SHALL treat its priority as `medium`. | ROOT-D68 |
| BOARD-R4 | Functional | THE SYSTEM SHALL store `rank` as a whole number from 1, unique within each status and priority band. | ROOT-D70 |
| BOARD-R5 | Functional | IF a task has no `rank`, THEN THE SYSTEM SHALL show it after the ranked tasks of its band, in `tasks.json` order. | BOARD-D3 |
| BOARD-R6 | Functional | THE SYSTEM SHALL show one lane per status from draft to done, and one collapsed lane for cancelled tasks at the end. | Defaults sheet, accepted 2026-12-04 |
| BOARD-R7 | Functional | THE SYSTEM SHALL show each status lane with four priority bands, in the order urgent, high, medium, and low. | ROOT-D69 |
| BOARD-R8 | Functional | THE SYSTEM SHALL order the cards of a band by rank, from 1 upward. | ROOT-D70 |
| BOARD-R9 | Functional | THE SYSTEM SHALL order the cards of the done lane by `updated`, newest first. | Defaults sheet, accepted 2026-12-04 |
| BOARD-R10 | Security | THE SYSTEM SHALL build every board text with `textContent`, and SHALL NOT use `innerHTML` in the page code. | Current code, `board.html` |
| BOARD-R11 | Security | THE SYSTEM SHALL render a PR value as a link only when it starts with `https://` or `http://`. | Current code, `board.html` |
| BOARD-R12 | Functional | Withdrawn by BOARD-D14. The page reads `tasks.json` directly, so no data element is needed. | BOARD-D14 |
| BOARD-R13 | Functional | Withdrawn by BOARD-D14. | BOARD-D14 |
| BOARD-R14 | Security | THE SYSTEM SHALL make no network request when the page runs. | BOARD-D14 |
| BOARD-R15 | Functional | Withdrawn by BOARD-D14. `specx.py` has no `render` command. | BOARD-D14 |
| BOARD-R16 | Functional | THE SYSTEM SHALL change only the `priority`, `rank`, `status`, `updated`, and `log` fields of a task when the user moves it. | BOARD-D14 |
| BOARD-R17 | Security | WHEN the user chooses the `.specx` folder, THE SYSTEM SHALL store the folder handle in IndexedDB, and SHALL NOT store any file content. | BOARD-D14 |
| BOARD-R18 | Functional | WHILE the page has a folder, THE SYSTEM SHALL read `tasks.json` every 2000 ms, and SHALL redraw when its `lastModified` value changes. | BOARD-D14 |
| BOARD-R19 | Functional | IF the user drops a draft task into To do, THEN THE SYSTEM SHALL set its status to `todo` only when its spec status is `approved`. | BOARD-D14, BOARD-D15 |
| BOARD-R20 | Functional | WHEN the user drops a card into a band, THE SYSTEM SHALL write the new priority and rank to `tasks.json`, and SHALL add one log entry for each changed field. | BOARD-D14 |
| BOARD-R21 | Functional | IF `tasks.json` changed after the last read, THEN THE SYSTEM SHALL show a message, and SHALL NOT write the file. | BOARD-D14 |
| BOARD-R22 | Functional | IF the browser has no File System Access API, THEN THE SYSTEM SHALL show the tasks of a `tasks.json` file that the user opens, and SHALL NOT offer a save. | BOARD-D14 |
| BOARD-R23 | Functional | WHILE the user drags a card, THE SYSTEM SHALL NOT redraw the lanes. | BOARD-D14 |
| BOARD-R24 | Functional | WHEN the user presses Alt and an arrow key on a focused card, THE SYSTEM SHALL move the card as a drop does. | BOARD-D3 |
| BOARD-R25 | Functional | IF a task is done or cancelled, THEN THE SYSTEM SHALL NOT move it. | BOARD-D3 |
| BOARD-R27 | Functional | WHEN the scaffold runs and `.specx/board/board.html` does not exist, THE SYSTEM SHALL copy the plugin page to `.specx/board/board.html`. WHEN `/specx:board` runs, THE SYSTEM SHALL copy the plugin page over `.specx/board/board.html`. | BOARD-D17 |
| BOARD-R28 | Functional | WHEN the page opens, THE SYSTEM SHALL show the tasks of `board/tasks.js` with no folder prompt. WHILE the page is open, THE SYSTEM SHALL reload `tasks.js` every 2000 ms. | BOARD-D18 |
| BOARD-R29 | Functional | WHEN the user saves a move, THE SYSTEM SHALL write `tasks.json` and `board/tasks.js` with the same data. | BOARD-D18 |
| BOARD-R30 | Functional | WHEN the user clicks a task card or presses Enter on a focused card, THE SYSTEM SHALL open a read-only panel with the task fields and its log. | User, 2026-12-06: "do 1 and 2 and we will handle board exactly how ponytail does it" |
| BOARD-R31 | Functional | THE SYSTEM SHALL show above the lanes the count of all tasks and the count of tasks in each status. | User, 2026-12-06: "do 1 and 2 and we will handle board exactly how ponytail does it" |
| BOARD-R32 | Functional | WHEN `specx.py board` runs, THE SYSTEM SHALL validate `tasks.json`, and SHALL write `.specx/board/board.html` with the tasks in it. | BOARD-D19 |
| BOARD-R34 | Functional | THE SYSTEM SHALL show the board page with no save control, and SHALL NOT write any file from the page. | BOARD-D19 |
| BOARD-R26 | Functional | THE SYSTEM SHALL open in a browser with no package, runtime, or server installed, and SHALL load no file from another address. | User, 2026-12-06: "the user can just use a browser to view it instead of requiring packages" |

Withdrawn by BOARD-D14: BOARD-R12, BOARD-R13, and BOARD-R15. Earlier versions also withdrew BOARD-R12 to BOARD-R24, BOARD-R27 to BOARD-R29, and BOARD-R33 of version 2, by BOARD-D13.

Withdrawn by BOARD-D19: BOARD-R18, BOARD-R20, BOARD-R21, BOARD-R22, BOARD-R28, and BOARD-R29. The page no longer reads `tasks.js`, no longer polls, and no longer writes files.

## 5. Acceptance criteria

**BOARD-AC1** (proves BOARD-R1, BOARD-R6, BOARD-R7) · e2e

- Given a folder with a `todo` task at `medium` rank 1 and a `todo` task at `urgent` rank 1
- When the user chooses the folder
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

**BOARD-AC6** (proves BOARD-R14, BOARD-R19) · e2e

- Given one `draft` task whose spec is `approved`
- When the user drags the card into To do
- Then `tasks.json` shows `todo` for that task, and the page made no request except to its own file

**BOARD-AC7** (proves BOARD-R19) · e2e

- Given one `draft` task whose spec is `draft`
- When the user drags the card into To do
- Then `tasks.json` still shows `draft`, and the page shows a message

**BOARD-AC8** (proves BOARD-R16, BOARD-R20) · e2e

- Given two `medium` tasks in To do
- When the user drags the second card into the `urgent` band
- Then `tasks.json` shows `urgent` for that task, and its log has one entry for the priority change

**BOARD-AC9** (proves BOARD-R18) · e2e

- Given the page has a folder open
- When another process writes a new title to `tasks.json`
- Then the page shows the new title within 4 seconds

**BOARD-AC10** (proves BOARD-R21) · e2e

- Given the page read `tasks.json`, and then another process wrote it
- When the user drags a card
- Then `tasks.json` keeps the title that the other process wrote, and the page either refuses the move or applies it to the new content

**BOARD-AC11** (proves BOARD-R2, BOARD-R3, BOARD-R4) · unit

- Given a `tasks.json` where one task has priority `critical`, another has rank 0, and two tasks in the same band have rank 1
- When `validate` runs
- Then it reports three problems, one for each defect

**BOARD-AC12** (proves BOARD-R22) · e2e

- Given a browser without the File System Access API
- When the user opens a `tasks.json` file
- Then the page shows the tasks, and no save control is visible

**BOARD-AC13** (proves BOARD-R24) · e2e

- Given a focused card in To do, with a card below it in the same band
- When the user presses Alt and ArrowDown
- Then the card is below the other card, and `tasks.json` shows the new rank

**BOARD-AC14** (proves BOARD-R25) · e2e

- Given one done task
- When the user drags it into To do
- Then `tasks.json` still shows `done`

**BOARD-AC18** (proves BOARD-R31) · e2e

- Given three tasks: two in To do and one in Done
- When the page opens
- Then the summary row shows 3 for Total, 2 for To do, and 1 for Done

**BOARD-AC19** (proves BOARD-R30) · e2e

- Given one in-progress task with files, a PR link, a dependency, and one log entry
- When the user clicks the card
- Then the panel shows the title, dependency, file, PR link, and log entry, and Escape closes it

**BOARD-AC20** (proves BOARD-R30) · e2e

- Given a focused card in To do
- When the user presses Enter
- Then the panel opens

Withdrawn by BOARD-D19: BOARD-AC7 to BOARD-AC11, BOARD-AC13, and BOARD-AC14. The page makes no moves and reads no file at run time. The Playwright tests AC1 to AC8, AC18, AC19, and AC20 cover the read-only page.

Withdrawn by BOARD-D14: the criteria that used `specx.py render` and the data element.

## 6. Design

### 6.1 Architecture

```mermaid
flowchart LR
  U[User] -- opens and chooses folder --> P[board.html in Chrome or Edge]
  P -- reads every 2 s, writes on move --> T[(.specx/tasks.json)]
  A[Agent edits tasks.json directly] -- writes --> T
```

- The page is one HTML file. It holds the styles and the code.
- The page has no build step and no server.
- The file `tasks.json` is the only data store. The page and the agents both write it.
- Live updates come from `tasks.json` only (BOARD-D14).

### 6.2 Technology

| Need | Choice | Version | Decision |
|---|---|---|---|
| Page | HTML, inline CSS, inline JavaScript | Not applicable | BOARD-D14 |
| Saving | File System Access API, `createWritable` | Chrome and Edge | BOARD-D14 |
| Folder handle store | IndexedDB | Browser built-in | BOARD-D14 |
| Packages | npm, `package-lock.json`, only `@playwright/test` | The npm of Node 24 | ROOT-D74 |
| Runtime for the end-to-end tests | Node.js | 24.23.0 | BOARD-D4 |
| End-to-end test | `@playwright/test`, pinned | 1.65.2 | ROOT-D75, BOARD-D4 |
| Unit tests | Python `unittest` | The Python the plugin already uses | ROOT-D67 |

### 6.3 Interfaces

**CLI.** None for the board or for updates. `specx.py` has no `render` and no `task set` command (BOARD-D16). `specx.py validate` checks `priority` and `rank`.


**Browser APIs.**

- `window.showDirectoryPicker({ mode: "readwrite" })` gives the `.specx` folder handle.
- `folder.getFileHandle("tasks.json")` gives the file handle.
- `file.lastModified` gives the change time that the poll compares.
- `handle.createWritable()` writes the whole file.
- IndexedDB stores the folder handle under the key `specx` in the database `specx-board`.

**File format.** `tasks.json` keeps the format of version 1: `{"version": ..., "tasks": [...]}`. The page writes it with two-space indentation and a final newline.

### 6.4 Data model

**Fields in each task in `tasks.json`**

| Field | Type | Nullable | Default | Rule |
|---|---|---|---|---|
| `priority` | string | No, when stored | `medium` when absent | One of `urgent`, `high`, `medium`, `low`. |
| `rank` | integer | Yes, absent before the first set | None | A whole number from 1. Unique within (`status`, `priority`). |
| `log` | list | Yes | Empty | Each entry is `{"time": ..., "text": ...}`. A board move adds one entry for each changed field. The text is `<field>: <old> -> <new> (board)`. |

**Validation rules**

- A `priority` outside the four levels is a problem.
- A `rank` that is not an integer of 1 or more is a problem.
- Two ranked tasks with the same `status`, `priority`, and `rank` is a problem. The message names both IDs (BOARD-D7).
- The messages are "<ID> has an unknown priority.", "<ID> has an invalid rank.", and "<ID> and <ID> have the same rank in <status>/<priority>." (BOARD-D6).
- The `task set` message "Nothing to change" keeps its text (BOARD-D8). The command is removed (BOARD-D16), so the text no longer appears.

**Move rules in the page**

- A move into another band renumbers the old band from 1, then inserts the task at the drop position and renumbers the new band.
- A draft task dropped into To do is appended to the end of the To do band for its priority. The draft band is renumbered (BOARD-D9).
- A done or cancelled task does not move (BOARD-R25).

**Migration.** None. Old tasks stay valid.

### 6.5 Flows

**View** (BOARD-R1, BOARD-R18)

1. The user opens `.specx/board/board.html` in Chrome or Edge, on the machine that holds the `.specx` folder.
2. The user chooses the `.specx` folder. The page stores the handle (BOARD-R17).
3. The page reads `tasks.json` and draws the lanes, bands, and cards.
4. Every 2 seconds the page reads `tasks.json` again. It redraws when `lastModified` changes and no drag is active.

**Move** (BOARD-R19, BOARD-R20, BOARD-R21)

1. The user drops a card, or presses Alt and an arrow key.
2. The page applies the move rules of §6.4 to a copy of the data.
3. The page reads `tasks.json` again. If `lastModified` changed, it shows a message and stops (BOARD-R21).
4. The page writes the copy to `tasks.json`, and redraws.

**Browser without the API** (BOARD-R22)

1. The page shows a button to open a `tasks.json` file.
2. The page draws the file. It has no save control.

### 6.6 Error handling

| Failure | What the user sees | Recovery |
|---|---|---|
| No folder chosen | A message that asks the user to open the folder | Choose the `.specx` folder. |
| Permission lost after a restart | An "Allow saving" button | Click the button and allow saving. |
| `tasks.json` is not valid JSON | A message with the parser error | Fix `tasks.json`. The page reads it again every 2 seconds. |
| `tasks.json` changed before a move | A message: "tasks.json changed. Drag the task again." | Drag the task again. |
| Write fails | A message with the error | Check the folder and the file. |
| Browser has no API | Read-only view with the open-file button | Use Chrome or Edge to save. |

### 6.7 Configuration

The poll interval is 2000 ms (BOARD-R18). No other setting.

### 6.8 Security

**Standard.** OWASP ASVS 5.0, level 1 (ROOT-D65). The executor copies the requirement IDs from the ASVS 5.0 list before review. The ID list is not in this spec. Not checked.

**Threat model**

| Category | Threat | Mitigation | Proof |
|---|---|---|---|
| Tampering | Task text runs as code | `textContent` only (BOARD-R10). | BOARD-AC1 and the grep check in §6.9 |
| Unsafe link | A PR value starts a `javascript:` link | `https://` or `http://` only (BOARD-R11) | BOARD-AC5 |
| Information disclosure | The page sends task data to another site | No network request (BOARD-R14) | BOARD-AC6 |
| Data loss | Two writers overwrite each other | Re-read before write, and refuse on change (BOARD-R21) | BOARD-AC10 |
| Elevation of privilege | The page writes files outside `.specx` | The page uses only the handle the user gave (BOARD-R17) | Code review, not automated |

**Content security policy.** The page sets `default-src 'none'`, with `script-src 'self' 'unsafe-inline'` and `style-src 'unsafe-inline'`. `'self'` lets the page load `board/tasks.js` from its own folder, and no other script. The page is one file, so its script and styles are inline. No other source is allowed. `img-src data:` is allowed. Reason: BOARD-R14.

**Input.** The page reads `tasks.json` and the user's file choice. It has no text input.

**Secrets.** None.

**Known limit.** The browser writes the whole file. It has no lock, so the re-read check of BOARD-R21 narrows the race, but it does not remove it. The Python command that used `.tasks.lock` is removed (BOARD-D16). No writer takes a lock now.

### 6.9 Testing strategy

| Level | Scope | Command | Proves |
|---|---|---|---|
| Unit, Python | Validation, the removed `task set` command, and the content of `board.html` | `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'` | BOARD-R2 to BOARD-R4, BOARD-R14, BOARD-AC11 |
| End-to-end | Folder choice, lanes, order, links, moves, live updates, fallback | `npm --prefix plugins/specx/board run e2e` | BOARD-AC1 to BOARD-AC14 |

**Browser test method.** A real folder picker cannot run in the headless test browser. The end-to-end tests inject a mock folder handle with `addInitScript`. The mock keeps the file content in memory and stores the modified time. The tests use the same calls as the real page. The real picker is checked by hand, not by a test. Not checked: the real picker in Chrome and Edge.

**Security checks.** The grep check `grep -n "innerHTML" plugins/specx/board/board.html` must find nothing and exit with status 1. BOARD-AC6 checks the network.

**Fixtures.** Each test creates its own mock folder with its own `tasks.json`, and does not share it with other tests.

### 6.10 Quality gates

| Gate | Criterion or threshold | Exact command | Run point | Failure policy | Decision |
|---|---|---|---|---|---|
| Unit tests, Python | All tests pass | `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| End-to-end | All tests pass | `npm --prefix plugins/specx/board run e2e` | Every pull request, in CI | Block | ROOT-D76, ROOT-D77 |
| Dependency audit | No high or critical advisory | `npm --prefix plugins/specx/board audit --audit-level=high` | Every pull request, in CI | Block | BOARD-D2 |

### 6.11 Observability

None. The page does not log.

### 6.12 Performance and limits

None. BOARD-D5 asks for one.

### 6.13 Migration and rollout

1. Release the board with plugin version 2.10.0.
2. Open `.specx/board/board.html` in Chrome or Edge, and choose the `.specx` folder.
3. A project on version 2.9 has `.specx/board/` from the server build. Those files are not used. Delete them by hand if they exist.
4. Rollback: install version 2.9.0. Not checked.

## 7. Shared with children

None: no children yet.

## 8. Children

None: no children yet.

## 9. Decisions

Board decisions ROOT-D60 to ROOT-D78 are answered in [the root spec](../spec.md). BOARD-D14 supersedes parts of them, as §2 states. The decisions below belong to this spec. The user delegated all five on 2026-12-04, so the agent chose each one. Each choice is shown for approval.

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

### BOARD-D14: The board is a plain HTML page that reads and writes tasks.json

- **Status:** answered (2026-12-06)
- **Question:** How should the board run, and how should it save and update?
- **Options:**
  1. A plain HTML page with inline CSS and JavaScript, imported with the plugin. The page reads and writes `.specx/tasks.json` in the browser. No server and no build step. Live updates come from `tasks.json` only.
  2. Keep the TypeScript page built with `tsc` (version 5).
- **Answer:** "lets take it back simple HTML which has drag and drop build in which get imported with the plugin, HTML Board with drag and drop features which updates the json, both the board and llm updates the json and the json is the backend for the html so real time updates get pushed via the json only, however this html look like itsaplan repos board." (user, 2026-12-06). Selected: option 1.
- **Saving:** "Write the file directly (Recommended)" (user, 2026-12-06). The page writes `tasks.json` with the File System Access API. Browsers without this API show the board read only.
- **Live updates:** "Re-read tasks.json every 2 seconds (Recommended)" (user, 2026-12-06). The page polls `tasks.json` every 2000 ms.
- **Look:** The user asked for the look of the itsaplan board. The color, radius, and font values are in the `:root` block of `board.html`.
- **Affects:** All of §4 to §6. Supersedes ROOT-D60, ROOT-D72, and ROOT-D73 for the board. Supersedes the TypeScript and server parts of BOARD-D10, BOARD-D11, and BOARD-D13. BOARD-D13 still applies to the absence of a server.

### BOARD-D17: Where the page is created

- **Status:** answered (2026-12-06)
- **Question:** Where should the board page live?
- **Options:**
  1. Copy the page into `.specx/board/board.html`, next to `tasks.json`. The scaffold creates it and `/specx:board` refreshes it.
  2. Keep the page only in the plugin folder, and open it from there.
- **Answer:** "the HTML should be created where the task json is" (user, 2026-12-06). Selected: option 1.
- **Affects:** BOARD-R27, §6.5, §6.13
- **Amended:** "Keep the HTML in the .specx/board folder, i have shared the folder over the network so it will work for me" (user, 2026-12-06). The page is `.specx/board/board.html`. The user mounts the project folder over the network, and the browser opens the mounted copy. This answers the open point of the remote machine.

### BOARD-D18: Show the board with no folder prompt

- **Status:** answered (2026-12-06)
- **Question:** A page opened from a file cannot read `tasks.json` without a folder prompt. Should the page read a `board/tasks.js` copy with a script tag instead, so the tasks show with no prompt?
- **Options:**
  1. Yes. The page loads `board/tasks.js`. The agent writes it after each change to `tasks.json`, and each save writes it too. Saving still needs the folder.
  2. No. Keep the folder prompt.
- **Answer:** "Yes do it, and instead of pushing it to a PR directly do it here so we can test and then we can raise the PR and make it live in production after the local review" (user, 2026-12-06). Selected: option 1. The work stays local until the user reviews it.
- **Amended:** "make the .js as the backend for the html which reads and updates the json" (user, 2026-12-06). The page reads `board/tasks.js` in every case. A save writes `tasks.json` and `tasks.js`.
- **Affects:** BOARD-R28, BOARD-R29, §6.8, rule §5

### BOARD-D16: Remove the task set command

- **Status:** answered (2026-12-06)
- **Question:** Should `specx.py task set` be removed, now that the LLM edits `.specx/tasks.json` directly (BOARD-D15)?
- **Options:**
  1. Remove the command, its lock, and its tests. The LLM and the board edit the file.
  2. Keep the command as an unused tool.
- **Answer:** "Yes approve it" (user, 2026-12-06). Selected: option 1. The command, its lock, and its six tests are removed.
- **Affects:** `specx.py`, `test_specx.py`, §3, §6.3, §6.8, §6.9

### BOARD-D15: Status change from the board and rule §5

- **Status:** answered (2026-12-06)
- **Question:** Rule §5 of the SpecX rules says: "Change a task status only with `specx.py task set`." BOARD-D14 lets the board move a draft task to To do by writing `tasks.json`. Which rule should apply?
- **Options:**
  1. Amend rule §5 in `plugins/specx/rules/RULES.md`, `.specx/RULES.md`, `CLAUDE.md`, and `AGENTS.md`. The board may move a draft task to To do when its spec is approved.
  2. Keep rule §5 as it is. Remove the draft-to-To-do drop from the board. A draft task moves to To do only with `task set`.
- **Recommendation:** Option 1. BOARD-D14 asks for the board to update `tasks.json`, and the drop is the only status change it makes.
- **Answer:** "LLM Updates the task.json and no python code is used to update it" (user, 2026-12-06). Selected: a new option 3. The LLM and the board both write `.specx/tasks.json` directly. No Python code updates it. Rule §5 now says this. The `task set` command stays in `specx.py` until the user approves its removal, because its tests are approved.
- **Affects:** BOARD-R19, rule §5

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

### BOARD-D19: The board page is built from tasks.json and is read only

- **Question:** How should the board get its data, and should it still save moves? Options: (1) a generated read-only page, (2) a generated page that keeps drag moves through the File System Access API, (3) keep the current page and copy only its visual design.
- **Answer:** "Generated, read-only page (Recommended for a Ponytail copy)" (user, 2026-12-06). Earlier, the user wrote: "handle board exactly how ponytail does it" and "copy and replace ours with it" (user, 2026-12-06).
- **Effect:** `specx.py board` builds `.specx/board/board.html` from `tasks.json`. The data is embedded in the page. The page has no polling, no `tasks.js`, and no save. Rule §5 changes to match. Withdrawn: BOARD-R18, BOARD-R20, BOARD-R21, BOARD-R22, BOARD-R28, BOARD-R29. Added: BOARD-R32, BOARD-R34.
- **Assumption (agent):** The generator reads the `board-data` slot of the plugin template. It escapes `<`, `>`, and `&` as JSON Unicode escapes, so task text cannot end the script element.

## 10. Milestones

| ID | Goal | Done when | Tasks |
|---|---|---|---|
| BOARD-M1 | The board works end to end: priority bands, drag and keyboard moves, the queue rule, live updates, and the CI checks | Open `board.html`, choose the `.specx` folder, drag a card into another band, and see the new priority in `.specx/tasks.json`. The CI checks pass on a pull request. | BOARD-T1, BOARD-T2, BOARD-T8, BOARD-T11 |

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

BOARD-T3 to BOARD-T7, BOARD-T9, and BOARD-T10 are superseded by BOARD-T11 (BOARD-D14). BOARD-T1 and BOARD-T2 still apply to `specx.py`. BOARD-T8 applies to the CI jobs and the docs, as BOARD-T11 changes them.

### BOARD-T11: Build the board as one HTML page that reads and writes tasks.json

- **Type:** feature
- **Milestone:** BOARD-M1
- **Covers:** BOARD-R1, BOARD-R14, BOARD-R16 to BOARD-R25, BOARD-AC1 to BOARD-AC14
- **Depends on:** BOARD-T2
- **Files:** `plugins/specx/board/board.html`, `plugins/specx/board/e2e/board.spec.ts`, `plugins/specx/board/playwright.config.ts`, `plugins/specx/board/package.json`, `plugins/specx/board/package-lock.json`, `plugins/specx/scripts/specx.py`, `plugins/specx/scripts/test_specx.py`, `plugins/specx/skills/board/SKILL.md`, `plugins/specx/skills/specx/SKILL.md`, `plugins/specx/skills/init/SKILL.md`, `README.md`, `.github/workflows/ci.yml`, `plugins/specx/.claude-plugin/plugin.json`, `plugins/specx/rules/RULES.md`, `.specx/RULES.md`, `CLAUDE.md`, `AGENTS.md`, `.specx/task-board/spec.md`, `.specx/STATUS.md`, `.specx/tasks.json`
- **Verification:** `python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'`: exit status 0. `npm --prefix plugins/specx/board run e2e`: exit status 0. `npm --prefix plugins/specx/board audit --audit-level=high`: exit status 0. `python3 plugins/specx/scripts/specx.py --root . validate`: exit status 0.

**Steps**

1. Remove the TypeScript sources, the template, the `tsc` build, and the `render` command.
2. Write `board.html` with the layout of §6.5, the styles of §6.2, and the rules of §6.4.
3. Write the Playwright tests for BOARD-AC1 to BOARD-AC14, with the mock folder of §6.9.
4. Remove the TypeScript packages from `package.json`. Keep `@playwright/test` at 1.65.2.
5. Update the CI board job, the skills, the README, the rules copies, and the plugin version (2.10.0).

**Done when:** BOARD-AC1 to BOARD-AC14 pass, and the four commands in Verification exit with status 0.


## 12. Assumptions

Assumptions made for version 6. Each one is an implementation detail, and you can change it.

1. The page is one file, `plugins/specx/board/board.html`, with inline CSS and JavaScript. Reason: BOARD-D14 asks for an HTML page that is imported with the plugin.
2. The page writes the whole file with `createWritable`. It does not write a temporary file first. Reason: the File System Access API has no atomic rename. A failed write can leave a partial file. The user can recover it from git.
3. The page does not take `.tasks.lock`. Reason: a browser cannot take that file lock. BOARD-R21 narrows the race, and §6.8 states the limit.
4. The log entries use the format of `task set`: `{"time", "text"}`, with the text `<field>: <old> -> <new> (board)`. Reason: the log format of the existing tasks.
5. The read-only fallback has an open-file button. Reason: BOARD-D14 asks for live views in other browsers, and the fallback is the only way to view there.
6. The keyboard moves use Alt and the arrow keys. Reason: BOARD-R24 keeps the keyboard moves of version 2 (BOARD-D3).
7. The colors, radius, font, and priority colors are the itsaplan values. Reason: BOARD-D14 asks for the look of the itsaplan board. The values are in the file, in the `:root` block.
8. The page polls the file every 2000 ms with `setInterval`. Reason: BOARD-D14, "Live updates" answer.
9. The spec status check reads the front matter of the task spec for the line `status: approved`. Reason: BOARD-R19 needs the spec status.

Not checked: the real folder picker in Chrome and Edge (§6.9). Firefox and Safari (only the read-only fallback). The ASVS 5.0 requirement IDs (§6.8).


## 13. Change log

| Version | Date | Change | Approved by |
|---|---|---|---|
| 1 | 2026-12-04 | Created from ROOT-D60 to ROOT-D78 and the BOARD-M1 milestone | — |
| 1 | 2026-12-04 | Approved. BOARD-D1 to BOARD-D5 answered by delegation ("You decide"). | user, "approve" |
| 3 | 2026-12-04 | Queue placement: append to the To do band (BOARD-D9) | user, "Go with option A" |
| 4 | 2026-12-05 | Page reads `tasks.json` with fetch; file view shows a message; moves stay on the server; the code of PR #42 is replaced (BOARD-D10 to BOARD-D12, BOARD-T9) | user, "Keep moves through the server", "Load .specx/tasks.json directly", "Replace it in a new PR" |
| 2 | 2026-12-04 | BOARD-T1 gaps closed: validation messages, unranked duplicates, "Nothing to change" text (BOARD-D6 to BOARD-D8) | user, "Use the proposed wording", "No, only ranked tasks can clash", "Leave it as is" |
| 5 | 2026-12-05 | The board is one page the user opens, with no server. Moves are withdrawn. Supersedes BOARD-D10 and BOARD-D11 (BOARD-D13, BOARD-T10) | user, "I dont want a server for the board" |
| 6 | 2026-12-06 | The board is a plain HTML page that reads and writes `tasks.json`. No server and no TypeScript build. Status is `draft` until this version is approved (BOARD-D14, BOARD-D15, BOARD-T11). | user, "lets take it back simple HTML ..."; "Write the file directly (Recommended)"; "Re-read tasks.json every 2 seconds (Recommended)" |
| 9 | 2026-12-06 | Requirement BOARD-R26: the board needs only a browser. `/specx:board` no longer runs Python. | user, "the user can just use a browser to view it instead of requiring packages" |
| 8 | 2026-12-06 | Removed the `specx.py task set` command, its `.tasks.lock`, and its six tests (BOARD-D16). | user, "Yes approve it" |
| 7 | 2026-12-06 | Rule §5 changed: the LLM edits `tasks.json` directly, and no Python code updates it (BOARD-D15). | user, "LLM Updates the task.json and no python code is used to update it" |
| 10 | 2026-12-06 | The page is copied to `.specx/board/board.html` by the scaffold and by `/specx:board` (BOARD-R27, BOARD-D17). | user, "the HTML should be created where the task json is" |
| 11 | 2026-12-06 | The page moves to `.specx/board/board.html` (BOARD-D17 amended). The user shares the folder over the network. | user, "Keep the HTML in the .specx/board folder, i have shared the folder over the network so it will work for me" |
| 12 | 2026-12-06 | The page shows `board/tasks.js` with no prompt, and each save writes it (BOARD-R28, BOARD-R29, BOARD-D18). | user, "Yes do it" |
| 13 | 2026-12-06 | The page reads `board/tasks.js` in every case, and a save writes both files (BOARD-D18 amended, BOARD-R28). | user, "make the .js as the backend for the html which reads and updates the json" |
| 14 | 2026-12-06 | The page shows a summary row of counts (BOARD-R31) and a read-only details panel for each card (BOARD-R30). | User, "do 1 and 2 and we will handle board exactly how ponytail does it" |
| 15 | 2026-12-06 | The page is built by `specx.py board` from `tasks.json`, with the data embedded and no save (BOARD-D19, BOARD-R32, BOARD-R34). Moves and live reload are withdrawn. | user, "Generated, read-only page (Recommended for a Ponytail copy)" |
