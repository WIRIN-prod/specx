# Status

Where the project stands, for the user to read at a glance. The main session updates this file whenever a task, milestone, or decision changes. Task details live in the specs; if this file and a spec disagree, the spec is the record, and the difference is a problem to fix.

## Migration to 2.0.0

- The record moved from `specx/` to `.specx/`. The task list moved from `TASKS.md` to `tasks.json`.
- The record's `.gitignore` block now ignores only `.specx/worktrees/` and `.specx/board/`.
- ROOT-T7 is `blocked`. Its release, v0.6.0, is superseded. Waiting for the user to cancel it or plan it again. It has no files recorded.
- ROOT-T5 is `in-progress` in the old TASKS.md, but this file says it is done. Waiting for the user to say which is correct.
- ROOT-P1-M5, ROOT-P1-M6, and ROOT-P1-M8 are `in-review`, with no pull request recorded. Waiting for the user to say whether they are merged.

## Now

The board shows `.specx/board/tasks.js` with no folder prompt (BOARD-D18, spec BOARD version 12, plugin 2.14.0). It is on branch `specx/board-tasks-js`, local only, for your review. Nothing is pushed. The test results are in the commit message.

The board is one HTML page: `plugins/specx/board/board.html`. It has no server and no build step (BOARD-D14, spec version 6, plugin 2.10.0, task BOARD-T11). It reads and writes `.specx/tasks.json`, and it reads the file every 2 seconds. Saving needs Chrome or Edge. Other browsers show the board read only. BOARD-T11 is in [pull request #46](https://github.com/WIRIN-prod/specx/pull/46), for your review. Nothing is merged. The earlier board work, BOARD-T3 to BOARD-T10, is superseded.

Task worktrees are now created at `.specx/<task-id>` in the project and removed when the task is complete (ROOT-D59, ROOT-T21). ROOT-T21 merged in [#25](https://github.com/WIRIN-prod/specx/pull/25).

ROOT-T6 (launch README) merged in [#18](https://github.com/WIRIN-prod/specx/pull/18). ROOT-T8 (rule 10: ASD-STE100) merged in [#5](https://github.com/WIRIN-prod/specx/pull/5). The plugin version is 0.5.4. ROOT-T5, the sample run in [specx-example](https://github.com/WIRIN-prod/specx-example), is done. Its NOTES phase merged as [pull request #1](https://github.com/WIRIN-prod/specx-example/pull/1). The findings report is [2026-11-19-ROOT-T11.md](_reviews/2026-11-19-ROOT-T11.md), after [2026-11-18-ROOT-T5.md](_reviews/2026-11-18-ROOT-T5.md). Your answers to the eight decisions ROOT-D35 to D42 are recorded. Seventeen findings map to twelve draft tasks (ROOT-T9 to T20). Finding F12 was already fixed in ROOT-T8. The spec is approved as version 14. The user approved every remaining task. ROOT-T11 merged in [#8](https://github.com/WIRIN-prod/specx/pull/8). ROOT-T12 merged in [#9](https://github.com/WIRIN-prod/specx/pull/9). ROOT-T13 merged in [#10](https://github.com/WIRIN-prod/specx/pull/10). ROOT-T14 merged in [#11](https://github.com/WIRIN-prod/specx/pull/11). ROOT-T15 merged in [#12](https://github.com/WIRIN-prod/specx/pull/12). ROOT-T16 merged in [#13](https://github.com/WIRIN-prod/specx/pull/13) with a Milestones table in the root spec. Two open points remain: which copy of a milestone is the record, and what "first-phase" means.

## Waiting on you

- Approve BOARD spec version 6 in `.specx/task-board/spec.md`. Its status is `draft` until you approve it. Its decision BOARD-D14 holds your words of 2026-12-06.
- BOARD-D15 and BOARD-D16 are answered (2026-12-06). The LLM edits `.specx/tasks.json` directly. `specx.py task set` and its lock are removed (plugin 2.12.0), as you approved.
- Check the folder picker by hand in Chrome or Edge. The automated tests use a mock folder, so the real picker is not tested.
- Approve the pull request for BOARD-T11, and close PR #44 (BOARD-T10). It is superseded by BOARD-T11.
- The specx:quick skill needs your decision on the approval rule. See the question in the chat.
- Approve the board pull request for BOARD-T9 (spec version 4). It changes the board to read `tasks.json` with `fetch`. A page opened from a file shows only a message. PR #42 (BOARD-T1 to T8) is merged; this PR replaces its page code.
- Review the BOARD assumptions in `.specx/task-board/spec.md`, section 12. Item 7 adds `@types/node`, which the spec did not list.
- The board phase: the user answered ROOT-D60 to ROOT-D64 on 2026-12-04. The board uses plain TypeScript, saves priority through a localhost server, uses four priority levels, and allows drags inside a lane only, with one exception: a Draft card with an approved spec may move to To do.
- The board phase BOARD is approved in the Milestones table of `.specx/spec.md` (version 16, 2026-12-04). Its spec folder is `.specx/task-board/`.
- The BOARD spec is drafted in `.specx/task-board/spec.md` (version 1) with eight draft tasks, BOARD-T1 to BOARD-T8. The BOARD spec is approved (version 1, 2026-12-04). Its eight tasks, BOARD-T1 to BOARD-T8, are `todo`. The next step is `/specx:execute`. The user delegated BOARD-D1 to BOARD-D5 on 2026-12-04. The agent chose each one, and the choices are in the spec for approval. PR #35 (the plain-JavaScript board redesign) does not match these decisions. Do not merge it.
Nothing. The rewrite spec ROOT-P1 is approved as version 3 (ROOT-D52). Its six milestones are `todo`. The next step is to write build-ready detail for milestone 1 before its build starts.
- Decide whether to replace the `/home/w1` paths in `_reviews/2026-11-07-ROOT-T4.md`, `2026-11-18-ROOT-T9.md`, and `2026-11-18-ROOT-T10.md` with repo-relative paths (ROOT-T6 done-when).
- Decide whether a 204 response with no body passes the literal-body check (ROOT-T10 item 1).
- Decide whether to change the spec template's error section (ROOT-T10 finding F6).
- Decide what execute does when no candidate main branch exists (ROOT-T13 open point).
- Decide whether to clarify `specx/RULES.md` line 11 about logged assumptions (ROOT-T12 review).

## Roadmap

SpecX itself has no stages or phases yet; its work is tracked as single items.

| Stage | Phase | Milestone | Progress | Version |
|---|---|---|---|---|
| — | — | ROOT-T3 | done | 0.5.1 |
| Ongoing | — | ROOT-T4 to T7 | T4 done; T5 in progress; T6 done; T7 todo; T8 done | 0.6.0 planned |
| Ongoing | — | ROOT-T9 to T20 | ROOT-T9 to T20 done | 0.6.x planned |

## Assumptions to check

| Assumption | Why | Task |
|---|---|---|
| The fallback and warning live in two small scripts run with `bash`, not inline in `hooks.json` | easier to read and test | ROOT-T4 |

## Latest review

[2026-11-18-ROOT-T5.md](_reviews/2026-11-18-ROOT-T5.md), after [2026-11-08-ROOT-T8.md](_reviews/2026-11-08-ROOT-T8.md), after [2026-11-07-ROOT-T4.md](_reviews/2026-11-07-ROOT-T4.md), after [2026-11-05-ROOT-T3.md](_reviews/2026-11-05-ROOT-T3.md) and [2026-11-03-ROOT-T3.md](_reviews/2026-11-03-ROOT-T3.md)
