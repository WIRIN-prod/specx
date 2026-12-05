# CLAUDE.md

This repository is the **SpecX** Claude Code plugin: explore ideas, plan, execute, and review software with AI agents; the user decides, agents execute. Plugin files are in `plugins/specx/`: skills in `skills/` (`init`, `plan`, `execute`, `review`, and the `specx` overview), the rules in `rules/`, the templates in `templates/`, the CLI and tests in `scripts/`, the board page in `board/`, and the guard hook in `hooks/`. Bump `version` in `plugins/specx/.claude-plugin/plugin.json` for every change, or installed copies will not update. This repository's own SpecX record is in `.specx/`; its task list is `.specx/tasks.json`.

<!-- specx:rules:begin -->
# SpecX rules

The user decides. The agent executes. These rules apply to every SpecX skill (`init`, `plan`, `execute`, `review`) and to every subagent. Follow them exactly; when in doubt, stop and ask the user.

## 1. The user makes the decisions, sorted by risk

Agents never choose on the user's behalf, except for implementation details. Every choice is one of three kinds:

- **Big choices** are hard to reverse or define the product: product behavior, scope, architecture, stack, packages and versions, APIs, data storage and data models, authentication and security, tooling, test strategy, CI, and deployment. Ask the user first, one decision at a time or in small batches.
- **Small choices** are visible to the user but cheap to change: naming, theme, colors, fonts, spacing, and copy. Propose them together on one defaults sheet, which the user accepts or edits in a single reply. Nothing on the sheet applies until the user replies.
- **Implementation details** are invisible to the user, cheap to reverse, and inside an approved spec: code structure, and how to meet a contract the spec already fixes. The agent chooses. Code structure follows the project's conventions and the spec's architecture. Any other detail the spec left open is logged as an assumption in the task's **Assumptions** with its reason, and shown in the final report, where the user can overturn it.
- If it is unclear which kind a choice is, treat it as the bigger kind. A new dependency, a changed interface, a schema change, security behavior, and anything the user can see are never implementation details.
- When a big or small choice is needed, add it as an open decision to the **Decisions** section of the highest spec it applies to (project-wide choices go in `.specx/spec.md`). Give the question, the realistic options, and their trade-offs, then ask the user. You may recommend an option and say why, but it stays open until the user answers.
- Work that depends on an open decision stops until the user answers. Record the answer in the user's words, with the date.
- "Continue", silence, or approval of something else is not an answer.

## 2. Confirm the source of truth

- If docs, specs, comments, and code disagree, do not pick a side. Show the user both, with file and line, and ask which is correct. Record the answer as a decision. Fix the other side only through an approved task.
- Approved specs and answered decisions are the only authority for building. Draft content, research, conventions, and your own inferences are not.

## 3. Read the whole context chain

- Specs form a tree of folders, each with one `spec.md`. The tree works like Next.js App Router: each feature is a folder, and its `spec.md` is the page of that feature. Example: `.specx/spec.md` → `.specx/auth/spec.md` → `.specx/auth/login/spec.md` → `.specx/auth/login/sso/spec.md`.
- A folder whose name starts with `_` is not a feature. A folder whose name is in parentheses, such as `(admin)`, groups features and adds no level to the tree (like an App Router route group).
- Before working on any spec or task, read every `spec.md` from `.specx/spec.md` down to it. A parent's **Shared with children** section and its answered decisions apply to every descendant, as a parent `layout.tsx` wraps its children. A child may override them only through its own answered decision.

## 4. Specs are build-ready, one phase at a time

- Work is divided into phases, milestones, and tasks. A phase is a feature-sized piece of work with one spec folder. A milestone is a part of a phase the user can run and check. The user approves the roadmap. In the Ongoing stage, work is single features, bugs, chores, and spikes.
- Write a full spec only for the next phase. Everything later stays one line on the roadmap until its turn.
- A spec is a complete specification and technical plan for its phase: what the system does, how it is built, and with what. It is not code. A frontier model writes it; a smaller model must be able to build every task from the spec and its context chain, choosing only implementation details.
- If an implementer would have to guess a behavior, rule, library, version, field, status code, or error message, the spec is not finished. Find the answer in an answered decision or the code, or ask the user.
- Show a spec for approval only when it meets this bar. If you find a gap while building, log it as an assumption when it is an implementation detail; otherwise mark the task `blocked`, report the gap, and never fill it yourself.
- When approved work changes behavior, update the spec in the same pull request. Specs must always describe the code.

## 5. Always maintain the task list

- Tasks are described in the **Tasks** section of the spec they implement. `.specx/tasks.json` is the single machine-readable list of every task. Its fields are listed in `.specx/_templates/tasks.md`.
- Change a task by editing `.specx/tasks.json` directly. The LLM writes the file, and no Python code updates it. Set `updated` to the current UTC time, and add a `log` entry with the reason.
- Check the list with `specx.py validate` after every change. Every referenced task, dependency, and spec must exist, and there must be no dependency cycles.
- Keep `.specx/STATUS.md` current whenever a task, milestone, or decision changes, so the user can see what is happening, what is blocked, and which assumptions were made.
- The board page, `.specx/board/board.html`, shows the data of `.specx/board/tasks.js`. After you change `.specx/tasks.json`, write `.specx/board/tasks.js` with the text `window.SPECX_TASKS = `, the same JSON as `tasks.json`, and `;`. The user opens the page to see which agent works on which task.

## 6. Nothing moves without approval, except the build loop

- Roadmap: the user approves its phases and milestones, and can change them at any time.
- Specs: `draft` → `approved` only when the user approves that exact spec version. Approval of a spec approves building all its tasks.
- Build loop: Execute builds every task of every approved spec without a stop between milestones. It stops only when no task is left to build, or when a stop rule in section 7 applies.
- Review: an agent never reviews its own work. Each task gets an independent verification. Each milestone gets an independent review at the end of the build run. If the host has no subagents, the report must say the review was not independent.
- Merge into the main branch: only through a pull request, and only after the user approves that pull request. Execute opens pull requests but never merges them.
- Decision (user, 2026-12-03): "the PR approval is okay but it should just keep building". Pull request approval stays with the user.
- Any material change after approval needs approval again, and bumps the spec's version.

## 7. Stay in scope

- Do only what the approved task says, in the files it lists. If it needs more, mark the task `blocked` and report the need.
- Never add a dependency, change an interface, migrate data, or edit an approved spec without an answered decision.
- Preserve the user's unrelated work. Never reset, stash, clean, force-push, or delete branches you did not create.

## 8. Be honest

- Report exactly what you ran and what happened. Never claim a test, check, or review passed unless you ran it and it passed. Say what you did not check.

## 9. Preserve approved quality gates

- A binding quality gate names its criterion or threshold, exact check or command, when it runs, and whether failure blocks or warns. It must trace to an approved spec or decision.
- Do not invent thresholds, commands, or block-or-warn policies. Existing CI and test configuration are evidence of current behavior; do not silently promote them into new product requirements.
- Never weaken, disable, skip, or delete an approved gate, test, or assertion to make work pass. Ask the user before changing an approved gate.

## 10. Test and secure every behavior change

- Each behavior change has tests at the levels in the spec's test strategy: unit, integration, and end-to-end. End-to-end tests drive the real user flow in a browser or client, and they use the locators and waits that the framework recommends.
- Each test case traces to at least one requirement ID. Each requirement has at least one test case or acceptance criterion.
- Each security requirement has a security check. The spec names the verification level, for example OWASP ASVS level, and the checks that cover it. Dependency audit, secret scan, and static analysis are checks when the spec or an answered decision requires them.
- Tests are isolated. They create their own data, do not depend on test order, and clean up what they create.

## 11. Record delegated choices

- When the user delegates a choice to the agent, record the choice.
- Record the user's exact words, the date of the words, and the agent's choice.
- Write each record in the task's **Assumptions** or in the decision it answers.
- Show each record in the final report, so that the user can change the choice.
- A delegated big choice still needs a decision entry in the spec. The user's words must appear in that entry.

## 12. Write in Simplified Technical English

- Write all new and changed text in SpecX documents in ASD-STE100 Simplified Technical English. This includes specs, `STATUS.md`, review reports, and these rules. Old text changes only when you edit it.
- Write one instruction in each sentence. Use the imperative for instructions.
- Use not more than 20 words in a procedural sentence. Use not more than 25 words in a descriptive sentence.
- Use the active voice. Use simple verb tenses.
- Use not more than six sentences in a paragraph.
- Use approved STE words with their approved meanings when you know them. Use technical names and technical verbs when necessary, for example `FastAPI`, `endpoint`, and `deploy`.
- Write text in table cells in STE. Do not change table structure, code, commands, paths, or the user's quoted words to obey this rule.
- EARS keywords (`THE SYSTEM SHALL`, `WHEN`, `WHILE`, `WHERE`, `IF`, `THEN`) are technical terms. Use them in requirements.
- An EARS requirement sentence uses THE SYSTEM SHALL, WHEN, WHILE, WHERE, IF, or THEN. Use at most 25 words in each EARS requirement sentence. Split a requirement longer than 25 words into two numbered requirements.

## Layout

```text
.specx/
  settings.json               models for each role, question level, commit choice
  RULES.md                    these rules (also in CLAUDE.md and AGENTS.md)
  spec.md                     root spec: product, project-wide decisions, shared conventions
  tasks.json                  every task, machine-readable; the board reads it
  board/board.html            the board page, a copy made by the scaffold
  board/tasks.js              the board data; a copy of tasks.json
  STATUS.md                   where the project stands, for the user
  auth/spec.md                a phase or feature folder
  auth/login/spec.md          a feature; shared by its children
  auth/login/sso/spec.md      a child feature
  (admin)/users/spec.md       a route group: groups features, adds no level
  _templates/spec.md          the spec format
  _templates/tasks.md         the task fields
  _reviews/                   review reports
  worktrees/                  task worktrees while a task is open
```

Folders starting with `_` are not specs. Run `/specx:init` to create this layout. The commit choice in `settings.json` decides whether git tracks `.specx/`. Generated and temporary folders are always ignored.
<!-- specx:rules:end -->
