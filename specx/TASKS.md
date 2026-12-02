# Tasks

Every task in this project, one row each. Task details live in the **Tasks** section of the spec linked in each row; keep both in step. For where the project stands, read [STATUS.md](STATUS.md).

Statuses: `draft` → `todo` → `in-progress` → `in-review` → `done`, plus `blocked` and `cancelled`. Types: `feature`, `bug`, `chore`, `spike`.

| Task | Title | Type | Milestone | Spec | Status | Parent | Depends on | PR |
|---|---|---|---|---|---|---|---|---|
| ROOT-T1 | Align SpecX workflows with agent-skills | feature | — | [ROOT](spec.md) | done | — | — | [#1](https://github.com/WIRIN-prod/specx/pull/1) |
| ROOT-T2 | Add the Explore pre-planning command | feature | — | [ROOT](spec.md) | done | — | ROOT-T1 | [#2](https://github.com/WIRIN-prod/specx/pull/2) |
| ROOT-T3 | Phased delivery and visible control | feature | — | [ROOT](spec.md) | done | — | ROOT-T2 | [#3](https://github.com/WIRIN-prod/specx/pull/3) |
| ROOT-T4 | Run the guard without `python3` | chore | — | [ROOT](spec.md) | done | — | ROOT-T3 | [#4](https://github.com/WIRIN-prod/specx/pull/4) |
| ROOT-T5 | End-to-end sample run | spike | — | [ROOT](spec.md) | in-progress | — | ROOT-T4 | — |
| ROOT-T6 | Launch README | chore | — | [ROOT](spec.md) | done | [#18](https://github.com/WIRIN-prod/specx/pull/18) | ROOT-T5 | merged |
| ROOT-T7 | Release v0.6.0 | chore | — | [ROOT](spec.md) | todo | — | ROOT-T5, ROOT-T6 | — |
| ROOT-T8 | Write SpecX documents in Simplified Technical English | chore | — | [ROOT](spec.md) | done | — | ROOT-T4 | [#5](https://github.com/WIRIN-prod/specx/pull/5) |
| ROOT-T9 | Add new TASKS.md columns on upgrade | bug | — | [ROOT](spec.md) | done | — | ROOT-T8 | [#6](https://github.com/WIRIN-prod/specx/pull/6) |
| ROOT-T10 | Require exact error bodies in specs | feature | — | [ROOT](spec.md) | done | — | ROOT-T9 | [#7](https://github.com/WIRIN-prod/specx/pull/7) |
| ROOT-T11 | Require a check that fails before the change | feature | — | [ROOT](spec.md) | done | — | ROOT-T10 | [#8](https://github.com/WIRIN-prod/specx/pull/8) |
| ROOT-T12 | Forbid pattern kills and limit build assumptions | chore | — | [ROOT](spec.md) | done | — | ROOT-T11 | [#9](https://github.com/WIRIN-prod/specx/pull/9) |
| ROOT-T13 | Ask for a branch only when several exist; commit the rule files | bug | — | [ROOT](spec.md) | done | — | ROOT-T12 | [#10](https://github.com/WIRIN-prod/specx/pull/10) |
| ROOT-T14 | Block pattern kills in SpecX worktrees | feature | — | [ROOT](spec.md) | done | — | ROOT-T12 | [#11](https://github.com/WIRIN-prod/specx/pull/11) |
| ROOT-T15 | Record delegated choices | feature | — | [ROOT](spec.md) | done | — | ROOT-T14 | [#12](https://github.com/WIRIN-prod/specx/pull/12) |
| ROOT-T16 | Place milestones in the root spec | chore | — | [ROOT](spec.md) | done | — | ROOT-T15 | [#13](https://github.com/WIRIN-prod/specx/pull/13) |
| ROOT-T17 | Make rule 10 hold for long requirements | chore | — | [ROOT](spec.md) | done | — | ROOT-T16 | [#14](https://github.com/WIRIN-prod/specx/pull/14) |
| ROOT-T18 | Stop plan from filling in behavior | bug | — | [ROOT](spec.md) | done | — | ROOT-T17 | [#15](https://github.com/WIRIN-prod/specx/pull/15) |
| ROOT-T19 | Group questions into rounds | chore | — | [ROOT](spec.md) | done | — | ROOT-T18 | [#16](https://github.com/WIRIN-prod/specx/pull/16) |
| ROOT-T20 | Use the installed version when a lookup times out | chore | — | [ROOT](spec.md) | done | — | ROOT-T19 | [#17](https://github.com/WIRIN-prod/specx/pull/17) |
| ROOT-T21 | Keep task worktrees in `.specx` and remove them when done | chore | — | [ROOT](spec.md) | done | — | — | [#25](https://github.com/WIRIN-prod/specx/pull/25) |
| ROOT-P1-M1 | Read the question level and model settings | feature | 1 | [ROOT-P1](rewrite/spec.md) | done | ROOT-P1 | — | [#19](https://github.com/WIRIN-prod/specx/pull/19) |
| ROOT-P1-M2 | Add the coding guide and its NOTICE file | feature | 2 | [ROOT-P1](rewrite/spec.md) | done | ROOT-P1 | ROOT-P1-M1 | [#20](https://github.com/WIRIN-prod/specx/pull/20) |
| ROOT-P1-M3 | Write the `plan` command and the plan template | feature | 3 | [ROOT-P1](rewrite/spec.md) | done | ROOT-P1 | ROOT-P1-M2 | [#21](https://github.com/WIRIN-prod/specx/pull/21) |
| ROOT-P1-M4 | Write the `execute` command for one task | feature | 4 | [ROOT-P1](rewrite/spec.md) | done | ROOT-P1 | ROOT-P1-M3 | [#22](https://github.com/WIRIN-prod/specx/pull/22) |
| ROOT-P1-M5 | Write the `verify` command with the standalone agent | feature | 5 | [ROOT-P1](rewrite/spec.md) | in-review | ROOT-P1 | ROOT-P1-M4 | — |
| ROOT-P1-M6 | Write `specx init`: the user chooses the model for each role | feature | 6 | [ROOT-P1](rewrite/spec.md) | in-review | ROOT-P1 | ROOT-P1-M5 | — |
| ROOT-P1-M7 | Remove the old commands, migrate, and release 1.0.0 | chore | 7 | [ROOT-P1](rewrite/spec.md) | done | ROOT-P1 | ROOT-P1-M6 | [#23](https://github.com/WIRIN-prod/specx/pull/23) |
| ROOT-P1-M8 | Merge the skills into one skill file, keep the slash commands, and add install steps | feature | 8 | [ROOT-P1](rewrite/spec.md) | in-review | ROOT-P1 | ROOT-P1-M7 | — |
