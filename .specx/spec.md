---
id: ROOT
title: SpecX
status: approved
version: 17
parent: none
depends_on: []
---

# ROOT: SpecX

The root spec for SpecX itself. The format is in [_templates/spec.md](../plugins/specx/templates/specx/_templates/spec.md); the rules are in [RULES.md](RULES.md).

## 1. Overview

**Purpose:** A Claude Code plugin that lets a user explore ideas, plan, execute, and review software with AI agents, where the user decides, and agents execute and log the implementation details they choose.

**In scope:**

- Four commands: `/specx:explore`, `/specx:plan`, `/specx:execute`, `/specx:review`
- A per-project `specx/` record: a tree of `spec.md` files, `TASKS.md`, and rules copied into `CLAUDE.md` and `AGENTS.md`

**Out of scope:**

- A CLI, and integrations for agents other than Claude Code (ROOT-D10)

## 2. Context chain

None (root).

## 3. Current state

- Plugin manifest: `plugins/specx/.claude-plugin/plugin.json`
- Skill: `plugins/specx/skills/specx/SKILL.md`; commands `plugins/specx/commands/{init,plan,execute,verify}.md` invoke it
- Guard hook and its self-check: `plugins/specx/hooks/`
- Rules and scaffold: `plugins/specx/templates/`

## 4. Requirements

| ID | Type | Requirement | Source |
|---|---|---|---|
| ROOT-R1 | Functional | THE SYSTEM SHALL offer the existing `/specx:plan`, `/specx:execute`, and `/specx:review` commands. | ROOT-D1 |
| ROOT-R2 | Functional | WHEN a big or small choice is needed, THE SYSTEM SHALL ask the user instead of choosing: big choices as open decisions, and small choices together on one defaults sheet. | ROOT-D9, ROOT-D25 |
| ROOT-R3 | Functional | IF docs and code disagree, THEN THE SYSTEM SHALL ask the user which is the source of truth. | ROOT-D9 |
| ROOT-R4 | Functional | THE SYSTEM SHALL keep `specx/TASKS.md` in step with every task in the spec tree. | ROOT-D9 |
| ROOT-R5 | Functional | WHEN executing, THE SYSTEM SHALL build each approved task in its own worktree and subagent, collect tasks on a delivery branch checked out in the main checkout that also carries every `specx/` change, and merge into the main branch only by pull request with a merge commit after the user approves. | ROOT-D2, D4, D5, D23, D26 |
| ROOT-R6 | Security | WHEN executing, THE SYSTEM SHALL run a strict model-run security review, by an agent that did not build the work, before opening a pull request. | ROOT-D3, ROOT-D25 |
| ROOT-R7 | Functional | IF a task needs a new decision, THEN THE SYSTEM SHALL stop that task and every related task, and let unrelated tasks continue. | ROOT-D6 |
| ROOT-R8 | Functional | THE SYSTEM SHALL write specs as one standard-format `spec.md` per folder, with decisions and tasks inside, in a parent/child tree where parents hold what children share. | ROOT-D11 |
| ROOT-R10 | Functional | THE SYSTEM SHALL write each spec, for the next phase only, as a complete specification and technical plan, not code (architecture, technology with versions, interface contracts and errors, data model, flows, state, failures, security, configuration, observability, performance, testing, rollout) that passes the build-ready check before it is shown for approval. | ROOT-D12, ROOT-D21 |
| ROOT-R9 | Functional | WHEN `/specx:plan`, `/specx:execute`, or `/specx:review` first runs in a project, or Explore first writes a framework, THE SYSTEM SHALL create the `specx/` layout and rules without a separate CLI. | ROOT-D10 |
| ROOT-R11 | Process | THE SYSTEM SHALL enforce only approved quality criteria and commands, record whether each failure blocks or warns, and require user approval before weakening an existing gate. | ROOT-D14 |
| ROOT-R12 | Functional | WHEN the user invokes `/specx:explore`, THE SYSTEM SHALL support a flexible back-and-forth ideation discussion that helps the user and model understand the problem, desired outcome, and possible directions. | ROOT-D15, ROOT-D17 |
| ROOT-R13 | Functional | WHEN an Explore discussion concerns an existing project, THE SYSTEM SHALL inspect relevant repository code, documentation, the applicable SpecX spec context chain, and `specx/TASKS.md` read-only, and cite factual repository claims as `path:line`, never reproducing secret values or unnecessary personal data in Explore responses, including quotations and summaries. | ROOT-D18 |
| ROOT-R14 | Process | DURING Explore, THE SYSTEM SHALL NOT create or modify project files, specs, decisions, or tasks unless the user asks it to write the framework, and then SHALL write only the framework parts of the root spec, its status, version, and change log, `specx/STATUS.md`, and any setup those need. | ROOT-D21, ROOT-D28 |
| ROOT-R15 | Functional | WHEN the user indicates an Explore discussion is ready to conclude, THE SYSTEM SHALL recap the idea, target users, desired outcomes, user-stated choices, constraints, non-goals, available repository evidence, and unresolved questions, ask whether to write the framework, then suggest `/specx:plan` without invoking it. | ROOT-D21 |
| ROOT-R16 | Functional | THE SYSTEM SHALL offer exactly these four commands: `/specx:explore`, `/specx:plan`, `/specx:execute`, and `/specx:review`. | ROOT-D15 |
| ROOT-R17 | Functional | WHEN planning, THE SYSTEM SHALL propose a roadmap of stages, phases, and milestones for the user to edit, and write specs and tasks for the next phase only. | ROOT-D21, ROOT-D22 |
| ROOT-R18 | Functional | THE SYSTEM SHALL type every task as `feature`, `bug`, `chore`, or `spike`, each with its own short record, and SHALL add a single item without a full planning pass. | ROOT-D24 |
| ROOT-R19 | Functional | THE SYSTEM SHALL ship the first phase as one pull request and each Ongoing item except a spike as its own, and ask the user to choose the pull request size for later phases. | ROOT-D23 |
| ROOT-R20 | Functional | WHILE building, THE SYSTEM SHALL let agents choose implementation details and SHALL log each non-structural choice as an assumption the user can overturn. | ROOT-D25 |
| ROOT-R21 | Functional | WHEN a milestone or item starts, THE SYSTEM SHALL show a short preview, and WHEN a milestone is built, THE SYSTEM SHALL show a demo with run steps, evidence, and assumptions, and wait for the user. | ROOT-D25 |
| ROOT-R22 | Functional | THE SYSTEM SHALL keep `specx/STATUS.md` current with what is happening, what is waiting on the user, and the assumptions made. | ROOT-D25 |
| ROOT-R23 | Process | WHEN a milestone is built, THE SYSTEM SHALL have it reviewed by an agent that did not build it, using `/specx:review`'s milestone mode. | ROOT-D25 |
| ROOT-R26 | Documentation | THE SYSTEM SHALL require every agent to write new and changed text in SpecX documents (specs, `TASKS.md`, `STATUS.md`, review reports, and the rules) in ASD-STE100 Simplified Technical English, and SHALL make `/specx:review` report breaks as low findings. | ROOT-D34 |
| ROOT-R25 | Security | WHERE `python3` is missing, THE SYSTEM SHALL run the guard with `python`, and IF neither runs Python 3, THEN THE SYSTEM SHALL show the user a warning at session start in SpecX projects and let work continue. | ROOT-D32 |
| ROOT-R24 | Security | WHERE the guard hook can run, THE SYSTEM SHALL deny edits outside a task's scope and require confirmation for merges and history-destroying git commands. | ROOT-D25 |

## 5. Acceptance criteria

**ROOT-AC1** (R1, R9)

- Given a project with the plugin installed and no `specx/` folder
- When the user runs `/specx:plan`
- Then `specx/RULES.md`, `specx/spec.md`, `specx/TASKS.md`, `specx/_templates/spec.md`, and rules sections in `CLAUDE.md` and `AGENTS.md` exist

**ROOT-AC2** (R11)

- Given a project with an approved quality gate naming its criterion, command, run point, and failure policy
- When an agent encounters or proposes a change that weakens that gate
- Then the agent reports the change and waits for the user's approval before applying it

**ROOT-AC3** (R12, R16)

- Given a user with an idea that is not ready to plan
- When they invoke `/specx:explore` and discuss it in a flexible back-and-forth
- Then exactly the four SpecX commands are offered and Explore helps clarify the problem, desired outcome, and possible directions without forcing a fixed questionnaire

**ROOT-AC4** (R13, R14)

- Given an existing repository with relevant code, documentation, and SpecX context
- When the user explores an idea about that project
- Then Explore reads relevant context without executing project code, changes no files unless asked to write the framework, cites repository claims as `path:line` without reproducing secret values or unnecessary personal data in responses, and asks the user to resolve any conflict between code and documentation

**ROOT-AC5** (R14, R15)

- Given a user who says the Explore discussion is ready to conclude
- When Explore returns its recap
- Then it includes the idea, target users, desired outcomes, user-stated choices, constraints, non-goals, available repository evidence (or says none was available), and unresolved questions, asks whether to write the framework, suggests `/specx:plan`, does not invoke Plan, and, if the user declines, leaves the repository unchanged

**ROOT-AC6** (R14, R15; ROOT-D28)

- Given a concluded Explore discussion
- When the user asks it to write the framework
- Then only `specx/spec.md` §1, §3, §6.1, §9, its status, version, and change log, `specx/STATUS.md`, and any missing setup change, and every decision the user did not make is recorded as `open`

**ROOT-AC7** (R17, R10)

- Given a framework and an approved roadmap with several phases
- When the user runs `/specx:plan`
- Then a full spec, defaults sheet, milestones, and tasks exist for the next phase only, and later phases stay one row in the root Children table

**ROOT-AC8** (R19, R21, R22, R23)

- Given an approved first milestone
- When `/specx:execute` builds it
- Then a preview comes first, `specx/STATUS.md` tracks the work, an independent agent reviews it, and a demo with run steps, evidence, and assumptions comes before the next milestone starts

**ROOT-AC9** (R20)

- Given a task whose spec leaves an internal, reversible detail open
- When a subagent reaches it
- Then it chooses, logs the assumption with a reason, and does not stop; if the gap is a new dependency, interface, schema change, security behavior, or anything visible, it stops and reports

**ROOT-AC10** (R24)

- Given a task worktree with a scope file, in a project with `specx/RULES.md`
- When an agent edits a file outside scope, or runs `gh pr merge`
- Then the edit is denied and the merge asks a person to confirm; `python3 plugins/specx/hooks/guard_test.py` proves this

## 6. Design

The plugin ships skills, templates, and a guard hook. Each planning or execution skill starts with the same setup step, which copies `plugins/specx/templates/` into the project. CI checks the manifests, the skill frontmatter, and that this repository's rules match the template. Explore is a conversation: it starts from the user's idea, reads relevant repository and SpecX context when the idea concerns an existing project, uses cited evidence to ground the discussion, and writes nothing until the user asks for the framework. It does not run project code or browse external sources unless the user explicitly asks for research. If no repository is available, it continues from the user's description and identifies repository facts as unknown. The user controls when the conversation ends; Explore then recaps the idea, stated choices, constraints, available evidence, and unresolved questions, offers to write the framework, and suggests `/specx:plan`. Plan is invoked only when the user runs it.

**Explore interaction contract:** The input is the user's idea and the current conversation. For an existing project, inspect only relevant source and documentation, `specx/TASKS.md`, and the full ancestor chain of any relevant `spec.md`; use read-only tools and cite repository claims as `path:line`. Do not execute project code or run tests, and do not alter files until the user asks for the framework. Browse external sources only when the user explicitly asks. Hold a flexible dialogue: follow the user's lead, clarify gaps, and surface possible directions with trade-offs without selecting one. If repository context is unavailable, say so and continue from the user's description. If code and documentation disagree, present both with locations and ask the user which is authoritative; carry their answer in the recap for Plan to record. The recap contains the idea, target users, desired outcomes, user-stated choices, constraints, non-goals, available repository evidence, and unresolved questions. The command is exposed as a plugin skill alongside Plan, Execute, and Review; no new runtime dependency is introduced.

**Delivery model:** Explore writes the framework: a new project's intended system, or an existing codebase's current one. Plan proposes stages (default Core, Essentials, Production, Ongoing), feature-sized phases inside them, and milestones inside each phase; the user edits this roadmap, which lives in the root Children table. Plan writes one spec per phase, only for the next phase, with big decisions asked individually and small ones on a single defaults sheet. In Ongoing, single features, bugs, chores, and spikes are added to the spec they belong to. Execute previews a milestone or item, builds each task in its own worktree and subagent on a delivery branch, verifies it, has an independent agent review it, demos it, and opens a pull request of the size the project chose.

**View and control:** `specx/STATUS.md` shows what is happening, what waits on the user, the roadmap, and logged assumptions. The guard hook runs on `PreToolUse` when Python 3 is available. It reads a scope file in the task worktree's git directory, denies an agent editing that file, and asks a person to confirm merges, force pushes, branch deletions on the remote, mirror pushes, pushes naming the main branch, rebase and `pull --rebase`, amend, filter-branch, hard reset, clean, stash, and discarding changes with checkout, switch, or restore, in projects that have `specx/RULES.md`. It sees file tools and command text only, catches edits outside a worktree only when the hook's cwd is that worktree, does not follow `cd` inside a command, and does nothing if Python 3 is missing, so the rules remain the primary control.

The workflow is compared with Addy Osmani's [agent-skills](https://github.com/addyosmani/agent-skills) reference pack:

| Reference capability | SpecX command and handling |
|---|---|
| Define, interview, refine ideas, spec-driven development | Plan confirms intent when unclear, proposes the roadmap, researches what the next phase touches, and writes build-ready specs for it. |
| Planning and task breakdown | Plan records broad capability/dependency maps in the parent Children table and creates approved vertical tasks. |
| Incremental implementation, context engineering, TDD, security, Git and shipping | Execute assigns each approved task its own worktree and subagent, follows the approved test method, runs checks, has an independent agent run review including security, demos each milestone, and uses a PR for merge approval. |
| Code review and quality | Review reports evidence-backed findings on correctness, readability/simplicity, architecture, security, and performance; it does not modify code. |
| Constraint-driven development | User-approved quality gates are captured in the root or relevant spec and checked throughout Plan, Execute, and Review. |
| API, UI, accessibility, observability, CI/CD, migration and documentation specialties | Use the relevant existing spec sections and task scope; no separate slash commands are added. |

The reference repository is [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills). SpecX keeps a focused four-command interface: `/specx:explore` for conversational idea exploration and the framework, `/specx:plan` for the roadmap and each phase's specifications and tasks, `/specx:execute` for approved implementation, and `/specx:review` for report-only review. Quality gates require user-approved criteria and commands, an explicit run point, and a block-or-warn policy; no numeric target or failure policy is assumed.

## 7. Shared with children

None.

## 8. Children

| Spec | Stage | Responsibility | Depends on | Build order | Version | Shared context and relation | Status |
|---|---|---|---|---|---|---|---|

## 9. Decisions

### ROOT-D1: SpecX commands

- **Status:** superseded (2026-10-29) by ROOT-D15
- **Question:** Which workflow commands should SpecX offer?
- **Answer:** "Only plan, execute, and review. Remove discover, specify, propose, approve, resume, the command wrappers, and `specx onboard`. Keep SpecX simple and to the point." (user, 2026-10-26)

### ROOT-D15: Pre-planning exploration command

- **Status:** answered (2026-10-29)
- **Question:** Should SpecX add a command for discussing an idea before formal planning, and what should it be called?
- **Answer:** "We should add one more slash command to specx" for discussing ideas before planning; the user selected `/specx:explore` from the proposed names. (user, 2026-10-29)

### ROOT-D16: Explore output

- **Status:** superseded (2026-11-03) by ROOT-D21
- **Question:** Should Explore create a file or task after the discussion?
- **Answer:** "Conversation only; recap and suggest `/specx:plan`." (user, 2026-10-29)

### ROOT-D17: Explore conversation style

- **Status:** answered (2026-10-29)
- **Question:** How should Explore guide the discussion?
- **Answer:** "Use a flexible back-and-forth discussion." (user, 2026-10-29)
- **Affects:** ROOT-R12, ROOT-AC3, ROOT-T2

### ROOT-D18: Repository context in Explore

- **Status:** answered (2026-10-29)
- **Question:** Should Explore inspect the existing repository, or leave codebase research to Plan?
- **Answer:** "Let it get the context from the repo and it help better during exporing basically its an ideation phase for both." (user, 2026-10-29)
- **Affects:** ROOT-R13, ROOT-AC4, ROOT-T2
### ROOT-D19: Sensitive repository evidence in Explore

- **Status:** answered (2026-10-29)
- **Question:** How should Explore handle secret values or unnecessary personal data it encounters in repository context that it may cite?
- **Options:**
  1. Never reproduce secret values or unnecessary personal data; identify the file and line and redact the value. Safer, but evidence is less verbatim.
  2. Quote repository evidence verbatim. More exact, but may expose secrets or personal data in the conversation.
- **Recommendation:** Option 1, to avoid disclosing sensitive values.
- **Answer:** "Redact secrets and unnecessary personal data." (user, 2026-10-29)
- **Affects:** ROOT-R13, ROOT-R15, ROOT-AC4, ROOT-AC5, ROOT-T2

### ROOT-D20: Command-count descriptions in repository documentation

- **Status:** answered (2026-10-29)
- **Question:** The approved spec and Explore skill define four commands, while `README.md:3,116`, `.claude-plugin/marketplace.json:3-4`, and `CLAUDE.md:3` describe three. Which is the source of truth, and may ROOT-T2 update these out-of-scope descriptions to match?
- **Options:**
  1. Four commands are correct; expand ROOT-T2 to update the README, marketplace descriptions, and CLAUDE.md. This keeps user-facing docs consistent but expands the approved file scope.
  2. Three commands are correct; do not add Explore and revise the approved spec/task. This preserves the existing descriptions but reverses the approved Explore feature.
- **Recommendation:** Option 1, because the user explicitly approved Explore and spec version 7. The user decides.
- **Answer:** "Four commands are correct; update the README, marketplace descriptions, and CLAUDE.md to match." (user, 2026-10-29)
- **Affects:** ROOT-R16, ROOT-T2

### ROOT-D2: Merge method and target branch

- **Status:** answered (2026-10-26)
- **Question:** How are approved changes merged, and into which branch?
- **Answer:** "Ask the user which branch is the main branch. Merge with a merge commit, through a pull request only." (user, 2026-10-26)

### ROOT-D3: Security review

- **Status:** answered (2026-10-26)
- **Question:** How should execute check security?
- **Answer:** "A model-run security review. The model chooses which tools to use, and its goal is to be very strict." (user, 2026-10-26)

### ROOT-D4: Worktree location

- **Status:** superseded by ROOT-D59 (2026-12-02)
- **Question:** Where are task worktrees created?
- **Answer:** "Next to the repository by default; the user can suggest another location." (user, 2026-10-26)

### ROOT-D5: Parallel execution

- **Status:** answered (2026-10-26)
- **Question:** How many subagents run at once?
- **Answer:** "The agent decides from the task graph. Each task gets its own subagent, so the user keeps control and the subagent gets its context from the task." (user, 2026-10-26)

### ROOT-D6: Decisions found during execution

- **Status:** answered (2026-10-26)
- **Question:** When a task needs a decision during execute, what stops?
- **Answer:** "Only that task, unless it is related to other tasks; then all related tasks stop." (user, 2026-10-26)

### ROOT-D7: Existing projects

- **Status:** answered (2026-10-26)
- **Question:** Migrate the old knowledge/proposals/plans layout or start fresh?
- **Answer:** "Start fresh." (user, 2026-10-26)

### ROOT-D8: Earlier unreviewed plans

- **Status:** answered (2026-10-26)
- **Question:** Should this redesign replace the unreviewed blueprint-lifecycle and agent-selection plans?
- **Answer:** "Yes, replace them." (user, 2026-10-26)

### ROOT-D9: Who decides

- **Status:** superseded in part (2026-11-03) by ROOT-D25, for implementation details and the defaults sheet
- **Question:** How much may SpecX agents decide on their own?
- **Answer:** "Nothing. Every decision, from architecture and packages down to theme and fonts, is asked of the user and approved before execution completes. The LLM is only the executor. Always maintain a task list. When docs and code disagree, confirm the source of truth with the user. Rules are added everywhere so agents follow them exactly." (user, 2026-10-26)

### ROOT-D10: Plugin-only distribution

- **Status:** answered (2026-10-26)
- **Question:** Claude Code showed every command twice (`/specx:plan` from the plugin and `/specx-plan` from `specx init`). Should the plugin or the CLI own setup?
- **Answer:** "Keep the plugin installation and let it handle initialization instead of the CLI. The CLI was needed for features that were removed." (user, 2026-10-26)

### ROOT-D11: Spec format and layout

- **Status:** answered (2026-10-26)
- **Question:** How should specs, decisions, and tasks be organized and written?
- **Answer:** "One `spec.md` per folder holding everything about that feature (decisions and tasks included, not separate files). Hierarchy like Next.js app router: `auth/login/spec.md` with children such as `auth/login/sso/spec.md`; what a parent holds is common to all children, and the parent spec carries the correlation and a parent task for each child task. Specs follow a standard spec format, not README prose." (user, 2026-10-26)

### ROOT-D12: Spec depth

- **Status:** answered (2026-10-26)
- **Question:** How detailed must a spec be?
- **Answer:** "The spec should be a complete plan on what to do, how to do it, and what to use, with technical and architecture details, so frontier models can write them up and then small models just follow the setup." (user, 2026-10-26)

### ROOT-D13: Specification, not code

- **Status:** answered (2026-10-26)
- **Question:** Should specs include code layout and code-level detail?
- **Answer:** "Code layout wouldn't be required; that can be decided by the LLM, but it should understand what we have planned. You don't need to give code-level details but need the technical layout for what needs to be done. Think of it not as a coding plan alone but as a specification detailed enough that just that one document gives the LLM enough details to know what to do, without needing to assume or guess anything." (user, 2026-10-26)

### ROOT-D14: Align SpecX skills with agent-skills

- **Status:** answered (2026-10-27)
- **Question:** How should SpecX compare with and use the `addyosmani/agent-skills` reference?
- **Answer:** "Compare our skills with the repo and see which skills align with what and if anything is missed add even if we want to add more slash command." The user approved the resulting plan: map the reference to SpecX, integrate compatible missing practices into Plan, Execute, and Review, keep the three existing commands, preserve per-task approval gates, and do not invent quality thresholds or policies. (user, 2026-10-27)
- **Reference:** [addyosmani/agent-skills](https://github.com/addyosmani/agent-skills), reviewed 2026-10-27.

### ROOT-D21: Framework first, then one phase at a time

- **Status:** answered (2026-11-03)
- **Question:** Writing every spec before any code delays a working codebase. How should the workflow change?
- **Answer:** "explore creates a framework which is needed to be build based on users ideas then plan starts and creates phases and milestone and just writes per phase specs and them starts with code so users get their 0.0.1 code base... same happens when its an existing code base where explore writes the the framework already build and plan updates the specs which is already created" (user, 2026-11-03). The user accepted the proposal that Explore writes only when asked: "Yes, this is better approach change it" (user, 2026-11-03).
- **Affects:** ROOT-R10, ROOT-R14, ROOT-R15, ROOT-R17, ROOT-AC4 to AC7, ROOT-T3

### ROOT-D22: Stages, phases, and milestones

- **Status:** answered (2026-11-03)
- **Question:** How is work divided, and who sets the division?
- **Answer:** "Users can decide llm gives them this question on these are the phases. Phases can also be divided into poc, auth, rbac. Basically around features and these phases can be part of core, essential, production etc." and "Phases will have sub parts called milestones where the core idea could be divided in to milestonez" (user, 2026-11-03)
- **Affects:** ROOT-R17, ROOT-AC7, ROOT-T3

### ROOT-D23: Pull request size

- **Status:** answered (2026-11-03)
- **Question:** How much work does one pull request carry?
- **Answer:** "Approve the whole phase 1 as a pr" (user, 2026-11-03). The size for later phases was not chosen for SpecX as a whole, so Execute asks it as a project-wide decision in each project.
- **Affects:** ROOT-R5, ROOT-R19, ROOT-T3

### ROOT-D24: Work after the first phases

- **Status:** answered (2026-11-03)
- **Question:** How is individual work bounded once the product exists?
- **Answer:** "each change is a feature or a bug or something else, each could be bounded by a user story" (user, 2026-11-03). The user then accepted the proposal of `feature`, `bug`, `chore`, and `spike` types with records suited to each: "Yes, this is better approach change it" (user, 2026-11-03).
- **Affects:** ROOT-R18, ROOT-T3

### ROOT-D25: Control through visibility and reversibility

- **Status:** answered (2026-11-03)
- **Question:** May agents make small, reversible implementation choices on their own if each is logged for the user to overturn at the milestone demo, alongside risk-sorted decisions, a milestone demo, a live status view, a preview, a separate reviewer, and hooks?
- **Answer:** "Yes, this is better approach change it and also review the review skills so that is aligned with it" (user, 2026-11-03)
- **Affects:** ROOT-R2, ROOT-R6, ROOT-R20 to R24, ROOT-AC8 to AC10, ROOT-T3

### ROOT-D26: Where `specx/` lives during Execute

- **Status:** answered (2026-11-05)
- **Question:** Plan never commits, so approved specs may not be on the delivery branch, and the post-merge `done` update cannot join a pull request that has already merged. Where do `specx/` changes go during Execute? (review finding H3)
- **Options:**
  1. Execute commits approved specs as the delivery branch's first commit, keeps `specx/` edits on that branch, and carries each `done` update in the next delivery. Everything goes through a PR, but `main` lags by one delivery.
  2. Plan gets its own small PR for approved specs, then Execute branches from them. `main` is always current on specs, but adds one more approval per phase.
  3. `specx/` status stays uncommitted in the main checkout until the user commits it. Simple, but spec updates and code can drift.
- **Recommendation:** Option 1, because it adds no approvals and keeps specs and code in one PR. The user decides.
- **Answer:** "A,a,a,a", answering ROOT-D26 to D29 in order (user, 2026-11-05). Option 1: approved specs become the delivery branch's first commit, `specx/` edits stay on that branch, and `done` updates go in the next delivery.
- **Affects:** Rule 4, ROOT-R5, ROOT-T3

### ROOT-D27: Commands that need confirmation

- **Status:** answered (2026-11-05)
- **Question:** Should the guard also ask before `git rebase`, `git commit --amend`, `git filter-branch`, `git branch -D`, `git push --delete`, `git push` to the main branch, `git checkout -- .`, `git restore .`, and `git worktree remove --force`? (review finding H5)
- **Options:**
  1. All of them, except `git branch -D` and `git worktree remove --force`, which Execute runs for spikes. Safer, but more prompts.
  2. Only commands that change shared history: `filter-branch`, `push --delete`, and pushes to the main branch. Fewer prompts, but local work can still be discarded unprompted.
- **Recommendation:** Option 1. The user decides.
- **Answer:** "A,a,a,a", answering ROOT-D26 to D29 in order (user, 2026-11-05). Option 1: also ask before `rebase`, `commit --amend`, `filter-branch`, `push --delete`, pushes to the main branch, `checkout -- .`, and `restore .`, but not `branch -D` or `worktree remove --force`.
- **Affects:** ROOT-R24, ROOT-T3

### ROOT-D28: What Explore may change in an approved root spec

- **Status:** answered (2026-11-05)
- **Question:** ROOT-AC6 allows only §1, §3, §6.1, and §9, but Explore also changes the status, version, and change log when the root spec is already approved. Which is correct? (review finding M8)
- **Options:**
  1. Widen ROOT-AC6 to include the status, version, change log, and `specx/STATUS.md`, which rules 5 and 6 require.
  2. Keep ROOT-AC6, and stop Explore from writing to an approved root spec. Changes then go through Plan.
- **Recommendation:** Option 1. The user decides.
- **Answer:** "A,a,a,a", answering ROOT-D26 to D29 in order (user, 2026-11-05). Option 1: widen ROOT-AC6 to include the status, version, change log, and `specx/STATUS.md`.
- **Affects:** ROOT-R14, ROOT-AC6, ROOT-T3

### ROOT-D29: AGENTS.md in this repository

- **Status:** answered (2026-11-05)
- **Question:** `specx/RULES.md` says the rules are also in `AGENTS.md`, but this repository has none. Which is correct?
- **Options:**
  1. Add `AGENTS.md` here with the same rules, and check it in CI.
  2. Keep it for user projects only, and say so in the rules.
- **Recommendation:** Option 1, so this repository follows its own layout. The user decides.
- **Answer:** "A,a,a,a", answering ROOT-D26 to D29 in order (user, 2026-11-05). Option 1: add `AGENTS.md` here with the same rules, and check it in CI.
- **Affects:** ROOT-T3

### ROOT-D30: Sample app for the end-to-end run

- **Status:** answered (2026-11-07)
- **Question:** What small app should SpecX build through Explore, Plan, Execute, and Review to prove the workflow before launch?
- **Answer:** "Notes API, Python (Recommended)": a small notes REST API in Python using FastAPI and SQLite. (user, 2026-11-07)
- **Affects:** ROOT-T5

### ROOT-D31: Where the sample lives

- **Status:** answered (2026-11-07)
- **Question:** Where should the sample app's repository live?
- **Answer:** "New public repo (Recommended)": `WIRIN-prod/specx-example` on GitHub, linked from the README. (user, 2026-11-07)
- **Affects:** ROOT-T5, ROOT-T6

### ROOT-D32: Guard without Python 3

- **Status:** answered (2026-11-07)
- **Question:** What should happen when no Python is found, as is common on Windows?
- **Answer:** "Fall back, then warn (Recommended)": try `python3`, then `python`; if neither exists, show a visible warning that the guard is off and let work continue. The README lists Python 3 as required. (user, 2026-11-07)
- **Affects:** ROOT-R25, ROOT-T4, ROOT-T6

### ROOT-D33: Public release

- **Status:** answered (2026-11-07)
- **Question:** When should the public release be tagged?
- **Answer:** "After the sample run (Recommended)": fix what the sample run finds, then tag v0.6.0 with release notes and set the repository's description and topics. (user, 2026-11-07)
- **Affects:** ROOT-T7

### ROOT-D34: Write SpecX documents in ASD-STE100

- **Status:** answered (2026-11-08)
- **Question:** Must agents write specs in ASD-STE100 Simplified Technical English, and how far does the rule reach?
- **Answer:** "For writting specs the agent should follow ASD-STE100 standard always this should be a rule make these change." Then: coverage "All SpecX documents (Recommended)"; strictness "Writing rules + known words (Recommended)", because the licensed dictionary cannot ship in the plugin; checking "Rule + review check (Recommended)"; existing text "New writing only (Recommended)". (user, 2026-11-08)
- **Affects:** ROOT-R26, ROOT-T8
- **Follow-up (2026-11-08):** after review finding F1, the user chose "Cells in STE, EARS allowed (Recommended)": write text in table cells in STE, keep the table structure, and use EARS keywords as technical terms. For F3 and F4, the user chose to fix both in ROOT-T8.

### ROOT-D35: Choices the user delegates

- **Status:** answered (2026-11-18)
- **Question:** How should SpecX record a choice that the user hands to the agent, such as "You choose what is right"?
- **Options:**
  - A. A new rule 11. The agent records the user's words, the date, and its choice. It shows the choice at the next demo. (Recommended: the choice stays visible and the user can overturn it.)
  - B. Record the choice only in the decision section. No rule is added.
  - C. Keep the current behavior. Nothing is recorded.
- **Answer:** "New rule 11 (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 finding F3.
- **Affects:** ROOT-T15

### ROOT-D36: Files that a command commits

- **Status:** answered (2026-11-18)
- **Question:** Which files do `/specx:explore`, `/specx:plan`, and `/specx:execute` commit?
- **Options:**
  - A. Explore never commits. Plan and execute commit `specx/`, `CLAUDE.md`, and `AGENTS.md` in the delivery commit. (Recommended: no file changed by a rule stays uncommitted.)
  - B. Commit only `specx/`. This is the current behavior.
  - C. Ask the user before each commit.
- **Answer:** "Explore never; plan/execute commit specx/, CLAUDE.md, AGENTS.md (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 findings F2 and F10.
- **Affects:** ROOT-T13, ROOT-T15

### ROOT-D37: Where milestones live before the phase spec exists

- **Status:** answered (2026-11-18)
- **Question:** Where does a milestone live before its phase spec is written?
- **Options:**
  - A. The root spec's **Children** table holds each milestone, with its goal and "done when" line. (Recommended: the roadmap stays in one place.)
  - B. `specx/STATUS.md` holds the milestones.
  - C. Write the phase spec before any milestone is named.
- **Answer:** "Root spec Children table (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 finding F4.
- **Affects:** ROOT-T16
- **Amended (2026-11-19):** the user chose option A, \"Choose option A\". The milestones go in a separate Milestones table in the root spec, not in the Children table. The Children table keeps one row per phase.

### ROOT-D38: Long EARS requirements under rule 10

- **Status:** answered (2026-11-18)
- **Question:** What does a requirement do when its EARS sentence is longer than 25 words?
- **Options:**
  - A. Split the requirement into two numbered requirements. Keep the 25-word limit. (Recommended: the rule stays simple.)
  - B. Allow EARS sentences up to 35 words.
- **Answer:** "Split into two requirements (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 finding F5.
- **Affects:** ROOT-T17

### ROOT-D39: Conjunctions in rule 10

- **Status:** answered (2026-11-18)
- **Question:** Does rule 10 change its sentences that join two instructions with "and"?
- **Options:**
  - A. Rewrite each sentence so that it holds one instruction. (Recommended: this follows rule 10 itself.)
  - B. Keep the current text.
- **Answer:** "Rewrite (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 finding F13.
- **Affects:** ROOT-T17

### ROOT-D40: Lookups that time out

- **Status:** answered (2026-11-18)
- **Question:** What does plan do when a package lookup times out?
- **Options:**
  - A. Use the installed tool version. Record the version and the timeout in the spec. (Recommended: planning continues without a network call.)
  - B. Stop and ask the user for the version.
- **Answer:** "Use installed version (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 finding F8.
- **Affects:** ROOT-T20

### ROOT-D41: Question rounds

- **Status:** answered (2026-11-18)
- **Question:** How many questions does one round ask?
- **Options:**
  - A. Group independent questions into one round, up to four. (Recommended: fewer replies from the user.)
  - B. Ask one question at a time.
- **Answer:** "Group up to four (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 finding F7.
- **Affects:** ROOT-T19

### ROOT-D42: Process kills by agents

- **Status:** answered (2026-11-18)
- **Question:** How does SpecX stop agents from killing processes by pattern?
- **Options:**
  - A. The guard hook denies `pkill` and `killall` inside SpecX worktrees. The build brief also forbids pattern kills. (Recommended: the rule is enforced, not only requested.)
  - B. The build brief forbids pattern kills. The hook does not change.
- **Answer:** "Hook denies it + brief (Recommended)". (user, 2026-11-18)
- **Source:** ROOT-T5 finding F18.
- **Affects:** ROOT-T12, ROOT-T14

### ROOT-D43: Question levels

- **Status:** answered (2026-12-02)
- **Question:** How many question levels does the setting offer?
- **Options:**
  - A. Three levels: minimal, balanced, full. (Recommended.)
  - B. Two levels.
- **Answer:** "Three levels (Recommended)". (user, 2026-12-02)
- **Source:** user request for a rewrite, 2026-12-02.
- **Affects:** ROOT-P1

### ROOT-D44: Model roles

- **Status:** answered (2026-12-02)
- **Question:** Who chooses the model for each role?
- **Options:**
  - A. A setting per role. The planner defaults to the session model. The executor and verifier default to a lower-tier model. (Recommended.)
  - B. The plugin fixes every model.
- **Answer:** "Setting per role (Recommended)". (user, 2026-12-02)
- **Source:** user request for a rewrite, 2026-12-02.
- **Affects:** ROOT-P1

### ROOT-D45: Current commands

- **Status:** answered (2026-12-02)
- **Question:** What happens to explore, plan, execute, and review?
- **Options:**
  - A. Replace them with plan, execute, and verify. (Recommended.)
  - B. Keep the old names as aliases.
- **Answer:** "Replace them (Recommended)". (user, 2026-12-02)
- **Source:** user request for a rewrite, 2026-12-02.
- **Affects:** ROOT-P1

### ROOT-D46: Plan format

- **Status:** answered (2026-12-02)
- **Question:** Where does the plan live?
- **Options:**
  - A. One plan file per phase, with tasks inside. (Recommended.)
  - B. Keep the spec-folder tree and write its content in ASD-STE100.
- **Answer:** "Keep the spec-folder tree". (user, 2026-12-02)
- **Source:** user request for a rewrite, 2026-12-02.
- **Affects:** ROOT-P1

### ROOT-D47: Coding guide source

- **Status:** answered (2026-12-02)
- **Question:** Does the coding guide copy the ponytail text, or point to the installed ponytail plugin?
- **Answer:** "copy the ponytail text into specx, yes". (user, 2026-12-02)
- **Note:** the ponytail project is MIT licensed (Copyright (c) 2026 DietrichGebert). The copy keeps the notice in a `NOTICE` file.
- **Affects:** ROOT-P1

### ROOT-D48: Verifier method

- **Status:** answered (2026-12-02)
- **Question:** How does the verifier check the work?
- **Answer:** "verifer understands the plan and then validates the test cases and then runs them all in a standalone agent with no context of what the planner or executer did". (user, 2026-12-02)
- **Affects:** ROOT-P1

### ROOT-D49: Model choice

- **Status:** answered (2026-12-02)
- **Question:** Who picks each model?
- **Answer:** "user chooses or if allowed model can choose". (user, 2026-12-02)
- **Affects:** ROOT-P1

### ROOT-D50: Question about data storage

- **Status:** answered (2026-12-02)
- **Question:** Should `minimal` ask about data storage?
- **Answer:** "Yes minimal should ask about data storage". (user, 2026-12-02)
- **Affects:** ROOT-P1

### ROOT-D51: Model choice at init

- **Status:** answered (2026-12-02)
- **Question:** Who sets the default models?
- **Answer:** "when specx is init user chooses models for each". (user, 2026-12-02)
- **Affects:** ROOT-P1

### ROOT-D52: Approval of the rewrite

- **Status:** answered (2026-12-02)
- **Question:** Are the rewrite spec, its task list, and its milestone previews approved?
- **Answer:** "approve for everything". (user, 2026-12-02)
- **Affects:** ROOT-P1

### ROOT-D53: Non-object settings

- **Status:** answered (2026-12-02)
- **Question:** Which message is raised when the settings file or its `models` value is not a JSON object?
- **Answer:** "Two messages (Recommended)". (user, 2026-12-02)
- **Affects:** ROOT-P1-M1

### ROOT-D54: Remaining settings errors

- **Status:** answered (2026-12-02)
- **Question:** Which messages cover a non-UTF-8 file, a directory path, and a non-string model value?
- **Options:**
  - A. Use message 2 for a non-UTF-8 file, message 1 for a directory, and add message "models.<role> must be a string." for a non-string value. (Recommended.)
  - B. Keep the current behavior.
- **Answer:** "You answer the open question based on recommendation and compelte the whole task". (user, 2026-12-02). The agent chose option A.
- **Affects:** ROOT-P1-M1

### ROOT-D55: Init step

- **Status:** answered (2026-12-02)
- **Question:** Where does the init step (ROOT-D51) go, since no milestone builds it?
- **Options:**
  - A. A new milestone. (Recommended.)
  - B. Fold it into a later milestone.
- **Answer:** "it becomes a new milestone". (user, 2026-12-02)
- **Affects:** ROOT-P1

### ROOT-D56: Name of the new plan skill

- **Status:** answered (2026-12-02)
- **Question:** What name does the new plan skill use until the old skill is removed?
- **Options:**
  - A. `plan-v1` until milestone 7. (Recommended: the old `plan` skill is still in use.)
  - B. Replace the old `plan` skill now.
- **Answer:** "2 you answer it". (user, 2026-12-02). The agent chose option A.
- **Affects:** ROOT-P1-M3

### ROOT-D57: Install through the skills package

- **Status:** answered (2026-12-02)
- **Question:** How does each skill get the settings script, the plan template, and the coding guide, when `npx skills` copies only `SKILL.md`?
- **Options:**
  - A. Copy the shared files into each skill folder with a build script, and check the copies in CI. The Claude plugin keeps working.
  - B. Move the skills to the repository root and drop the Claude plugin. The guard hook is lost.
  - C. Plugin only. Do not publish through `npx skills`.
- **Answer:** "Plugin only". (user, 2026-12-02). Option C applies. Option A is the recommended option. The user chose C, and the `npx skills` package is not supported in 1.0.0.
- **Affects:** ROOT-P1, release 1.0.0

### ROOT-D58: One skill file

- **Status:** answered (2026-12-02)
- **Question:** How is SpecX packaged so that `npx skills` and the Claude plugin both work?
- **Answer:** "We can merge everything into one skill file, we can still use the / commands for everything and skills can be used to install the skill file and for plugin the skill ask the agent to add it or install it from our repo". (user, 2026-12-02). The agent reads this as: one self-contained `SKILL.md` holds every mode. The slash commands stay. The skill tells the agent how to install the plugin from the repository.
- **Supersedes:** ROOT-D57 (Plugin only) for packaging.
- **Affects:** ROOT-P1, milestone 8

### ROOT-D59: Task worktree location and cleanup

- **Status:** answered (2026-12-02)
- **Question:** Where are task worktrees created, and when are they removed?
- **Answer:** "the specx folder should be created in the same codebase folder under a . folder which can them be deleted ones it is completed instead of creating them and never cleaning them up" (user, 2026-12-02). The agent reads this as: each task worktree is created at `.specx/<task-id>` in the project root. Execute adds `.specx/` to `.gitignore`. Execute removes the worktree with `git worktree remove` after the task is complete, without `--force`.
- **Supersedes:** ROOT-D4 (worktree location)
- **Affects:** ROOT-P1 (milestones 4 and 5), ROOT-T21

### ROOT-D60: Board toolchain

- **Status:** answered (2026-12-04)
- **Question:** Which toolchain should the SpecX board use: plain TypeScript, React with Vite, or Next.js?
- **Options:**
  1. Plain TypeScript, no framework, compiled with `tsc` into one file that ships with the plugin.
  2. React and Vite. Closer to itsaplan, with more packages and a dev server.
  3. Next.js, as itsaplan uses. A full app framework; heavier than the board needs.
- **Answer:** "we should go with typescript so its more details and we can keep it simple" (user, 2026-12-04). Selected: option 1, plain TypeScript, no framework.
- **Affects:** the board phase (to be planned)

### ROOT-D61: Saving a priority change from the board

- **Status:** answered (2026-12-04)
- **Question:** How should a drag change a task's priority?
- **Options:**
  1. A local server, started by the board command, bound to localhost only. Each drag saves to `tasks.json` at once.
  2. A save file. The browser keeps the new order, and a command writes it into `tasks.json`.
  3. Read-only. Priority is set with `specx.py task set --priority`.
- **Answer:** "Local server" (user, 2026-12-04). Selected: option 1.
- **Affects:** the board phase (to be planned). Port, origin checks, and security checks are open for planning.

### ROOT-D62: Priority levels

- **Status:** answered (2026-12-04)
- **Question:** Which priority levels should a task have?
- **Options:**
  1. Low, medium, high, urgent. The levels itsaplan uses.
  2. P0 to P3, with P0 the most urgent.
- **Answer:** "Low, medium, high, urgent" (user, 2026-12-04). Selected: option 1.
- **Affects:** the board phase (to be planned); the `tasks.json` fields.

### ROOT-D63: Where a card may be dragged

- **Status:** answered (2026-12-04)
- **Question:** Where may a card be dragged on the board?
- **Options:**
  1. Inside its own lane only. A drag reorders or sets priority. Status changes stay with `specx.py task set`.
  2. Between lanes, including To do. A drag can change status.
- **Answer:** "Inside a lane only" (user, 2026-12-04). Selected: option 1, with the one exception in ROOT-D64.
- **Affects:** the board phase (to be planned).

### ROOT-D64: Dragging a card into To do

- **Status:** answered (2026-12-04)
- **Question:** Dragging a card into To do should queue it, so an agent picks it up. Which cards may be dragged there?
- **Options:**
  1. Draft cards whose spec is approved. The board runs `specx.py task set --status todo` for that card.
  2. Draft cards from any spec. This would queue work before its spec is approved.
  3. No drag into To do. Queuing stays with `/specx:execute` and the CLI.
- **Answer:** "I meant to move them on board so agent picks it up" (user, 2026-12-04), then "Draft cards whose spec is approved" (user, 2026-12-04). Selected: option 1.
- **Agent reading, not yet confirmed by the user:** this is the one drag that crosses lanes. It is the exception to ROOT-D63.
- **Affects:** the board phase (to be planned). The approval rule for specs in section 6 of `RULES.md`.

### ROOT-D65: Security level for the board's local server

- **Status:** answered (2026-12-04)
- **Question:** Which OWASP ASVS version and level should the board's local server meet?
- **Options:**
  1. ASVS 5.0, level 1. The baseline checks for a local tool.
  2. ASVS 5.0, level 2. Adds stronger checks for sessions, cryptography, and logging.
- **Answer:** "ASVS 5.0, level 1 (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written)

### ROOT-D66: Port of the board's local server

- **Status:** answered (2026-12-04)
- **Question:** How should the local server choose its port?
- **Options:**
  1. Fixed port 8787. If the port is taken, the command stops and names it.
  2. A free port chosen by the OS, printed on start.
- **Answer:** "Fixed port 8787 (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written)

### ROOT-D67: Test levels for the board phase

- **Status:** answered (2026-12-04)
- **Question:** Which test levels should the BOARD phase require?
- **Options:**
  1. Unit, integration, and end-to-end. The browser test for drag and drop uses Playwright.
  2. Unit and integration only. Drag and drop is checked by hand.
- **Answer:** "Unit, integration, and end-to-end (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written)

### ROOT-D68: Priority of a task with no stored priority

- **Status:** answered (2026-12-04)
- **Question:** What priority should a task have when `tasks.json` does not store one?
- **Options:**
  1. medium. Existing tasks get medium until someone drags them.
  2. No priority. Existing tasks sit in a separate group until someone sets one.
- **Answer:** "medium (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written); the `tasks.json` fields (ROOT-D62)

### ROOT-D69: Drag model inside a lane

- **Status:** answered (2026-12-04)
- **Question:** How should a drop inside a lane express both the card's order and its priority?
- **Options:**
  1. Priority bands inside each lane: urgent, high, medium, low. A drop into a band sets its priority. A drop inside a band sets its order.
  2. A priority dropdown on each card. A drop inside a lane only sets the order.
  3. Order only, with no priority levels. This reverses ROOT-D62.
- **Answer:** "Priority bands inside each lane (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written); ROOT-D61, ROOT-D62, ROOT-D63

### ROOT-D70: Storing the order inside a lane

- **Status:** answered (2026-12-04)
- **Question:** Where should the order inside a lane or band be stored?
- **Options:**
  1. An integer `rank` field. A drop renumbers the cards in that lane.
  2. A fractional key. A drop writes a key between its two neighbors.
- **Answer:** "Integer `rank` field (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written); the `tasks.json` fields

### ROOT-D71: Request check on the board's local server

- **Status:** answered (2026-12-04)
- **Question:** How should the local server refuse requests from other web pages?
- **Options:**
  1. Origin check only. A write is accepted only when its Origin header is `http://localhost:8787` or `http://127.0.0.1:8787`.
  2. Origin check and a token. The server prints a random token in the board URL, and each write must send it.
- **Answer:** "Origin check only (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written); ROOT-D65

### ROOT-D72: Runtime of the board's local server

- **Status:** answered (2026-12-04)
- **Question:** Which runtime should the board's local server use?
- **Options:**
  1. Python standard library, in `specx.py`. No new runtime. It calls the same locked, validated code as `task set`.
  2. TypeScript on Node. A second runtime. The server and the page share types.
- **Answer:** "Python standard library, in specx.py (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written)

### ROOT-D73: TypeScript version

- **Status:** answered (2026-12-04)
- **Question:** Which TypeScript version should the board pin?
- **Options:**
  1. `typescript` 6.0.3, exact pin. The version itsaplan declares.
  2. `typescript` ^6.0.3, a range. Minor releases can change the compiled output.
- **Answer:** "typescript 6.0.3, exact pin (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written)

### ROOT-D74: Package manager for the board build

- **Status:** answered (2026-12-04)
- **Question:** Which package manager should the board's build use?
- **Options:**
  1. npm, with `package-lock.json` committed.
  2. bun, the tool itsaplan uses for its API.
- **Answer:** "npm, with package-lock.json committed (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written)

### ROOT-D75: End-to-end test tool for the board

- **Status:** answered (2026-12-04)
- **Question:** Which tool should run the end-to-end drag-and-drop test?
- **Options:**
  1. `@playwright/test` on Node, pinned.
  2. Python `playwright`, called from `test_specx.py`.
- **Answer:** "@playwright/test on Node, pinned (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written); ROOT-D67

### ROOT-D76: Checks in CI

- **Status:** answered (2026-12-04)
- **Question:** Should CI run the typecheck, the unit tests, and the end-to-end test on every pull request?
- **Options:**
  1. Yes, on every pull request.
  2. Typecheck and unit tests only. The end-to-end test runs by hand.
- **Answer:** "Yes, on every pull request (Recommended)" (user, 2026-12-04). Selected: option 1.
- **Affects:** BOARD (task-board spec, to be written); `.github/workflows/ci.yml`

### ROOT-D77: Failure policy of the board checks

- **Status:** answered (2026-12-04)
- **Question:** If the typecheck, unit tests, or end-to-end test fails in CI, what should happen?
- **Options:**
  1. Block the pull request.
  2. Warn only.
- **Answer:** "Block the pull request (Recommended)" (user, 2026-12-04). Selected: option 1. Each check is a binding quality gate under SpecX rule 9.
- **Affects:** BOARD (task-board spec, to be written); ROOT-D76

### ROOT-D78: Node.js line for the board build

- **Status:** answered (2026-12-04)
- **Question:** Which Node.js version should the board's build and tests pin?
- **Options:**
  1. Node 24 LTS. The current long-term support line.
  2. Node 22 LTS. The previous long-term support line.
- **Answer:** "Node 24 LTS (Recommended)" (user, 2026-12-04). Selected: option 1. The exact patch version is recorded as an assumption in the task-board spec for your review.
- **Affects:** BOARD (task-board spec, to be written)

## Milestones

| Phase | Name | Goal | Milestone | Check | Spec folder | Status |
|---|---|---|---|---|---|---|
| BOARD | Task board | The SpecX board shows tasks as a build board and lets the user set priority by drag, in TypeScript (ROOT-D60 to ROOT-D64). | BOARD-M1: the board works end to end | Run `/specx:board`, drag a card inside its lane, and see the new priority in `.specx/tasks.json`. | `.specx/task-board/` | approved (2026-12-04) |
| ROOT-P1 | SpecX rewrite | Plan, execute, and review as skills, with one approved spec | ROOT-P1-M1 to ROOT-P1-M8 | Each milestone's done-when in `.specx/rewrite/spec.md`. | `.specx/rewrite/` | approved (2026-12-04) |

The spec folder is `task-board`, not `board`, because `.specx/board/` holds the generated board files.

## 10. Tasks

### ROOT-T1: Align SpecX workflows with agent-skills

- **Status:** done
- **Type:** feature
- **Milestone:** —
- **Parent:** None
- **Depends on:** None
- **Covers:** ROOT-R1, ROOT-R11, ROOT-AC1, ROOT-AC2
- **Decisions:** ROOT-D14
- **Files:** `plugins/specx/skills/`, `plugins/specx/templates/`, `specx/`, `CLAUDE.md`, `AGENTS.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** frontier, because this coordinates workflow and rule changes across the plugin and its canonical spec
- **Branch / worktree / PR:** `codex/specx-workflows-0.4.1` / current checkout / [#1](https://github.com/WIRIN-prod/specx/pull/1)

**Steps**

1. Compare the reference capabilities with Plan, Execute, and Review; retain the three-command interface.
2. Add confirmed intent and capability mapping, vertical task slicing, approved quality-gate capture, and source/trade-off handling to Plan.
3. Add user-approved TDD handling, structured check-failure diagnosis, and spec-gap stopping to Execute.
4. Add five review dimensions, evidence-backed remedies, and quality-gate integrity checks to Review.
5. Update the spec template and mirrored rules; bump the plugin patch version.

**Verification**

- Confirm ROOT-D14 and the workflow alignment are retained in approved root spec version 6.
- Confirm all rules copies match the canonical template.
- Confirm plugin metadata remains valid and only the three intended command skills are present.
- Manually check the intent, capability-map, TDD-choice, failed-check, five-dimension review, and gate-weakening scenarios.

**Log**

- 2026-10-27: implementation started after the user approved the comparison plan.
- 2026-10-27: implemented workflow guidance, refreshed scaffold and rule copies, and bumped plugin to 0.4.1. PowerShell checks confirmed manifest validity, synchronized rules, the three-skill inventory, and `git diff --check` passed. No application test suite was run.
- 2026-10-29: committed as `e478624`, pushed on `codex/specx-workflows-0.4.1`, and opened PR #1.

- 2026-10-29: PR #1 merged into `main` as merge commit `55a7d0b`.

### ROOT-T2: Add the Explore pre-planning command

- **Status:** done
- **Type:** feature
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T1 (both tasks change the command inventory, plugin skills, CI validation, and root spec)
- **Covers:** ROOT-R12, ROOT-R13, ROOT-R14, ROOT-R15, ROOT-R16, ROOT-AC3, ROOT-AC4, ROOT-AC5
- **Decisions:** ROOT-D15, ROOT-D16, ROOT-D17, ROOT-D18, ROOT-D19
- **Files:** `plugins/specx/skills/explore/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`, `.github/workflows/ci.yml`, `README.md`, `.claude-plugin/marketplace.json`, `CLAUDE.md`, `specx/spec.md`, `specx/TASKS.md`
- **Model:** frontier, because the command's interaction boundary and handoff behavior must be specified before implementation
- **Branch / worktree / PR:** `specx/ROOT-T2` / a worktree next to the repository / [#2](https://github.com/WIRIN-prod/specx/pull/2)

**Steps**

1. Add `/specx:explore` as a flexible ideation conversation grounded in relevant read-only repository and SpecX context.
2. Specify its evidence use, no-write boundary, recap contents, and explicit handoff to `/specx:plan` without creating files or tasks during Explore.
3. Update command-count validation and bump the plugin patch version after ROOT-T1 is merged.
4. Update the README, marketplace descriptions, and CLAUDE.md to describe all four commands, as approved in ROOT-D20.

**Verification**

- Confirm all four commands are discoverable: `/specx:explore`, `/specx:plan`, `/specx:execute`, and `/specx:review`.
- Confirm Explore reads relevant project context read-only, cites evidence, and asks the user to resolve code/documentation conflicts.
- Confirm an Explore session creates or modifies no files or tasks and ends with a recap and a `/specx:plan` suggestion without invoking Plan.
- Confirm root spec and `TASKS.md` agree on task IDs, decisions, status, and dependency.

**Log**

- 2026-10-29: user requested a pre-planning discussion command, selected `/specx:explore`, approved conversation-only output with a recap and `/specx:plan` suggestion, selected flexible back-and-forth discussion, and asked Explore to use repository context as part of ideation.
- 2026-10-29: user approved exact root spec version 6 and ROOT-T2. Task was `todo` while ROOT-T1 was awaiting merge.

- 2026-10-29: user approved execution: "Implement it"; branch `specx/ROOT-T2` uses `main` as the confirmed base and PR target.
- 2026-10-29: PR #1 merged into main as merge commit 55a7d0b, satisfying the dependency. The user confirmed main as base/PR target and approved execution with: Implement it. ROOT-T2 resumed in this worktree, then was blocked by ROOT-D20 before commit/PR preparation.
- 2026-10-29: security review identified an unresolved secret-redaction rule for repository citations; ROOT-D19 was answered by the user: redact secrets and unnecessary personal data. Spec version 7 was approved. A mismatch was then found between the four-command spec/skill and repository descriptions that still say three; ROOT-D20 was answered by the user: four commands are authoritative, and the README, marketplace descriptions, and CLAUDE.md should be updated. Spec version 8 is approved; ROOT-T2 resumed.

- 2026-11-03: `gh pr view 2` shows PR #2 merged on 2026-10-29; status corrected to `done`.

### ROOT-T3: Phased delivery and visible control

- **Status:** done
- **Type:** feature
- **Story:** As a SpecX user, I want working code early and a clear view of what the agents do, so that I can steer without answering every question up front.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T2
- **Covers:** ROOT-R2, ROOT-R5, ROOT-R6, ROOT-R10, ROOT-R14, ROOT-R15, ROOT-R17 to R24, ROOT-AC4 to AC10
- **Decisions:** ROOT-D21, ROOT-D22, ROOT-D23, ROOT-D24, ROOT-D25, ROOT-D26, ROOT-D27, ROOT-D28, ROOT-D29
- **Files:** `plugins/specx/`, `.github/workflows/ci.yml`, `.claude-plugin/marketplace.json`, `README.md`, `CLAUDE.md`, `AGENTS.md`, `specx/`
- **Model:** frontier, because this changes the workflow across every command and the rules
- **Branch / worktree / PR:** `specx/ROOT-T3` / main checkout / [#3](https://github.com/WIRIN-prod/specx/pull/3)
- **Assumptions:** None.

**Steps**

1. Rewrite Explore, Plan, Execute, and Review to the delivery and control model in §6.
2. Update the rules and sync every copy; add `STATUS.md`, milestones, and task types to the scaffold.
3. Add the guard hook with a self-check, run it in CI, and bump the plugin version.
4. Update the README, marketplace description, and this spec.

**Verification**

- `python3 plugins/specx/hooks/guard_test.py`: prints `guard ok`
- The checks in `.github/workflows/ci.yml` pass.
- Run one real project through Explore, Plan, and Execute to check ROOT-AC6 to AC9. Not done yet.

**Log**

- 2026-11-03: the user discussed the design and instructed: "Yes, this is better approach change it and also review the review skills so that is aligned with it".
- 2026-11-03: implemented in the working tree. Spec version 9 stays `draft` until the user approves this exact version.
- 2026-11-03: the user approved spec version 9: "Approve and proceed".
- 2026-11-03: independent review (`specx/_reviews/2026-11-03-ROOT-T3.md`) found 5 high, 8 medium, and 8 low findings. Fixed H1, H2, H4 and the spellings in H5, M1 to M7, L1 to L6, and L8. H3, the rest of H5, M8, and L7 need the user: ROOT-D26 to D29. Blocked until answered. Plugin bumped to 0.5.1; spec version 10 is `draft`.
- 2026-11-05: the user answered ROOT-D26 to D29: "A,a,a,a". Applied all four; resumed. Spec version 10 awaits approval.
- 2026-11-05: second independent review (`specx/_reviews/2026-11-05-ROOT-T3.md`) found no critical or high findings, 3 medium and 6 low. Fixed all except L6 (quoted text prompts), a known guard limit.
- 2026-11-05: the user approved spec version 10: "Yes". Pushed `specx/ROOT-T3` and opened a pull request; the link is recorded after merge.
- 2026-11-05: PR #3 merged into `main` as merge commit `4e0584b`.

### ROOT-T4: Run the guard without `python3`

- **Status:** done
- **Type:** chore
- **Why:** on Windows `python3` is often missing, so the guard silently does nothing (ROOT-D32).
- **Done when:** with `python3` missing the guard runs through `python`; with no Python 3 at all, a SpecX project shows a warning at session start; the self-check proves both.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T3
- **Covers:** ROOT-R25
- **Decisions:** ROOT-D32
- **Files:** `plugins/specx/hooks/`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the behavior is fully stated in ROOT-R25
- **Branch / worktree / PR:** `specx/ROOT-T4` / `specx-ROOT-T4` / [#4](https://github.com/WIRIN-prod/specx/pull/4)
- **Assumptions:** The fallback is a small `run-guard.sh` and the warning a `check-python.sh`, both run with `bash`, rather than inline shell in `hooks.json`; easier to test.

**Steps**

1. Make the guard's hook command try `python3`, then `python`, and stay silent if neither runs.
2. Add a session-start hook that, in a project with `specx/RULES.md`, warns the user when no Python 3 is found.
3. Extend the self-check to run both commands with no Python on the path.

**Verification**

- `python3 plugins/specx/hooks/guard_test.py`: prints `guard ok`
- A live headless session still denies an out-of-scope write.

**Log**

- 2026-11-07: created after the user asked for all four launch fixes: "do all four".
- 2026-11-07: the user approved spec version 11, tasks ROOT-T4 to T7, and starting T4: "Yes".
- 2026-11-07: start point `a352cbe`. Built in worktree `specx-ROOT-T4` with a scope file; the main session built it instead of a subagent because the change is three small files. `guard_test.py` passed (also run from `/`). Live headless sessions: an out-of-scope write was denied, and with Python removed from `PATH` the session showed "SpecX: the guard hook is off because Python 3 was not found". Plugin bumped to 0.5.2. Not tested on Windows.
- 2026-11-07: independent review [2026-11-07-ROOT-T4.md](_reviews/2026-11-07-ROOT-T4.md): no high findings, 2 medium, 5 low. The user approved fixing M2, L1, L3, and L4 in this task: "do the fixes". The warning now finds the project from the git top level, needs Python 3.7, and tests cover a broken `python3` and a subfolder start; each new test was seen failing with its fix undone. `guard_test.py` passed from the repo and from `/`; live sessions denied an out-of-scope write and showed the warning from a subfolder with no Python. Plugin 0.5.3. M1 stays open: Windows unverified. L2 and L5 left as they are.
- 2026-11-07: CI passed; the user approved PR #4: "Yes". Merged as `23237e6`.

### ROOT-T5: End-to-end sample run

- **Status:** in-progress
- **Type:** spike
- **Question:** Does SpecX work from start to finish on a real project, and what breaks?
- **Time limit:** the first phase of the sample app (Core stage) through one merged pull request.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T4
- **Covers:** None: a spike
- **Decisions:** ROOT-D30, ROOT-D31
- **Files:** `specx/` (findings only); the sample's own files live in `WIRIN-prod/specx-example`
- **Model:** frontier, because it judges the workflow itself
- **Branch / worktree / PR:** —
- **Assumptions:** None yet.

**Steps**

1. Create the public repository `WIRIN-prod/specx-example`.
2. Run `/specx:explore` and write the framework for a FastAPI and SQLite notes API, then `/specx:plan` for the roadmap and the first phase, then `/specx:execute` for its milestones and pull request, then `/specx:review`. SpecX asks the user its own decisions there.
3. Record every problem SpecX shows in a review report here, and bring each fix back as a new task through `/specx:plan`.

**Verification**

- The sample repository has a merged first-phase pull request, its specs, `STATUS.md`, and review reports.
- A findings report exists in `specx/_reviews/`.

**Log**

- 2026-11-07: created.
- 2026-11-07: the user approved the preview, including creating the public repository: "Yes t5 approve".
- 2026-11-07: created `WIRIN-prod/specx-example` (public, README only). The user chose to have the main session drive the run with the 0.5.3 skills from this repository: "Option A".
- 2026-11-18: the findings report is [2026-11-18-ROOT-T5.md](_reviews/2026-11-18-ROOT-T5.md). It lists 18 findings. None is a task yet. Each must go through `/specx:plan` and get user approval.

### ROOT-T6: Launch README

- **Status:** done
- **Type:** chore
- **Why:** new users need to know why SpecX exists, what it needs, and what a session looks like; the README is mostly upgrade notes.
- **Done when:** the README has a why, requirements (Python 3, `gh`, a git remote), a short walkthrough linking the sample repository, and upgrade notes moved to the end; no personal path remains in the repository.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T5
- **Covers:** None: documentation
- **Decisions:** ROOT-D31, ROOT-D32
- **Files:** `README.md`, `specx/spec.md`
- **Model:** mid, because the copy must match the skills exactly
- **Branch / worktree / PR:** `specx/ROOT-T6` / `../specx-ROOT-T6` (removed) / [#18](https://github.com/WIRIN-prod/specx/pull/18), merged
- **Assumptions:** None yet.

**Steps**

1. Rewrite the README's opening, requirements, and walkthrough; keep install and rules; move upgrade notes to the end; use "SpecX" consistently.
2. Replace the Windows user path in ROOT-T2's record with "a worktree next to the repository".
3. Show the copy to the user as a defaults sheet before committing.

**Verification**

- Every command, file, and step named in the README exists in the skills.
- `grep -rn 'C:\\Users' .` finds nothing.

**Log**

- 2026-11-07: created.
- 2026-11-19: the user approved the preview of ROOT-T6: \"yes\". The build starts in worktree `../specx-ROOT-T6`. The copy is shown as a defaults sheet before it is committed.
- 2026-11-19: the builder committed 671eb62. The user approved the README copy: \"yes, approve the README\". The independent review passed with notes, and two wording fixes were made in 02b2dc9 ([report](_reviews/2026-11-19-ROOT-T6.md)). Open for the user: whether to replace `/home/w1` paths in three review reports (done-when says no personal path remains).
- 2026-11-24: the user approved pull request #18: \"yes\". The pull request was merged in 9a9385c. The worktree and branches were removed. The task is done, except the personal-path item, which stays open until the user answers.


### ROOT-T7: Release v0.6.0

- **Status:** todo
- **Type:** chore
- **Why:** a tagged release and a described repository for the public launch (ROOT-D33).
- **Done when:** tag `v0.6.0` and its GitHub release exist with notes, the plugin version is 0.6.0, and the repository has a description and topics the user approved.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T5, ROOT-T6, and every fix task the sample run creates
- **Covers:** None: release
- **Decisions:** ROOT-D33
- **Files:** `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small
- **Branch / worktree / PR:** —
- **Assumptions:** None yet.

**Steps**

1. Bump the plugin to 0.6.0 through a pull request.
2. After it merges, tag `v0.6.0` and create the GitHub release with notes the user approved.
3. Set the description and topics the user approved.

**Verification**

- `gh release view v0.6.0` shows the release; `gh repo view` shows the description and topics.

**Log**

- 2026-11-07: created.

### ROOT-T8: Write SpecX documents in Simplified Technical English

- **Status:** done
- **Type:** chore
- **Why:** the user wants every spec in ASD-STE100 (ROOT-D34).
- **Done when:** the rules have rule 10 with the text below in all four copies; `/specx:review` checks it; CI passes.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T4
- **Covers:** ROOT-R26
- **Decisions:** ROOT-D34
- **Files:** `plugins/specx/templates/RULES.md`, `specx/RULES.md`, `CLAUDE.md`, `AGENTS.md`, `plugins/specx/skills/review/SKILL.md`, `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`, `README.md`
- **Model:** small, because the rule text is fixed here
- **Branch / worktree / PR:** `specx/ROOT-T8` / `specx-ROOT-T8` / [#5](https://github.com/WIRIN-prod/specx/pull/5)
- **Assumptions:** None yet.

**Rule text** (added after rule 9, before **Layout**):

```markdown
### ROOT-T9: Add new TASKS.md columns on upgrade

- **Status:** done
- **Type:** bug
- **Why:** ROOT-T5 finding F1. An upgraded project keeps the old `TASKS.md` table.
- **Done when:** The plan upgrade step adds each missing column to an existing `TASKS.md` and keeps every row.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T8
- **Covers:** None: bug fix.
- **Decisions:** None: the fix follows the current template.
- **Files:** `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/templates/specx/TASKS.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is one step
- **Branch / worktree / PR:** `specx/ROOT-T9` / `../specx-ROOT-T9` / [#6](https://github.com/WIRIN-prod/specx/pull/6)
- **Assumptions:** None yet.

**Steps**

1. Add a step to plan step 0.2 that compares the `TASKS.md` header with the template.
2. Add each missing column with `—` in every row.
3. Bump the plugin version.

**Verification**

Run the upgrade on a copy of an old `TASKS.md`. Every row keeps its values, and the new columns appear.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".

### ROOT-T10: Require exact error bodies in specs

- **Status:** done
- **Type:** feature
- **Why:** ROOT-T5 findings F11 and F16. A spec named an error body in words, and the build agent chose one form.
- **Done when:** The build-ready check fails for an error row without a literal body, and for an error described in two different ways.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T9
- **Covers:** None: the check is a planning step.
- **Decisions:** ROOT-D34 for the text rules.
- **Files:** `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/templates/specx/_templates/spec.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the check is one list
- **Branch / worktree / PR:** `specx/ROOT-T10` / `../specx-ROOT-T10` / [#7](https://github.com/WIRIN-prod/specx/pull/7)
- **Assumptions:** None yet.

**Steps**

1. Add a build-ready item: every error row has a literal body.
2. Add a build-ready item: one error has one description across the specs.
3. Bump the plugin version.

**Verification**

Review the plan skill text. It contains both items, and each item names a failing example.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-18: the user approved the preview of ROOT-T10: \"approve the preview of ROOT-T10\". The build starts in worktree `../specx-ROOT-T10`.
- 2026-11-18: the builder committed 048abc0, d34a299, and 9a47a70. Two independent reviews asked for changes; the third review passed the wording fixes ([report](_reviews/2026-11-18-ROOT-T10.md)). Open for the user: the 204 rule (a 204 with no body fails item 1) and template section 6.3 (F6).
- 2026-11-18: the user approved the demo and the merge: \"yes\". The 204 question was not answered and stays open. The pull request merged as [#7](https://github.com/WIRIN-prod/specx/pull/7).

### ROOT-T11: Require a check that fails before the change

- **Status:** done
- **Type:** feature
- **Why:** ROOT-T5 findings F14 and F15. A test passed on code that it should have failed on, and nothing caught it.
- **Done when:** The build-ready check asks whether each check fails on the code before the change. Execute runs that check on a copy before merge.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T10
- **Covers:** None: the check is a planning and execution step.
- **Decisions:** None.
- **Files:** `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/skills/execute/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is two steps
- **Branch / worktree / PR:** `specx/ROOT-T11` / `../specx-ROOT-T11` / [#8](https://github.com/WIRIN-prod/specx/pull/8)
- **Assumptions:** None yet.

**Steps**

1. Add a build-ready item: the check fails on the code before the change.
2. Add an execute step: run each new check on a copy of the code before the change, outside the worktree, before merge.
3. Bump the plugin version.

**Verification**

Review both skill files. Each change names the check and the copy.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T11 and every other task: \"Yes all task are approved keep going\". The build starts in worktree `../specx-ROOT-T11`.
- 2026-11-19: the builder committed 6675a1b. The independent review found a high issue in the copy step and two medium ones. The fix is 1ce0b25 and f8fe379. The re-review passed with notes ([report](_reviews/2026-11-19-ROOT-T11.md)). The delivery branch merged the task at e762e95.
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#8](https://github.com/WIRIN-prod/specx/pull/8) at `b32aed7`. CI passed.

### ROOT-T12: Forbid pattern kills and limit build assumptions

- **Status:** done
- **Type:** chore
- **Why:** ROOT-T5 findings F17 and F18. A build agent killed processes it did not own, and it listed spec-fixed behavior as assumptions.
- **Done when:** The build brief forbids pattern kills and lists only spec-open choices.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T11
- **Covers:** None: the brief text.
- **Decisions:** ROOT-D42
- **Files:** `plugins/specx/skills/execute/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the brief is one block
- **Branch / worktree / PR:** `specx/ROOT-T12` / `../specx-ROOT-T12` / [#9](https://github.com/WIRIN-prod/specx/pull/9)
- **Assumptions:** None yet.

**Steps**

1. Add to the build brief: never use `pkill`, `killall`, or a pattern kill. Stop a server only by its saved process ID.
2. Add to the build brief: list only choices the spec leaves open. Cite the spec line for any other point.
3. Bump the plugin version.

**Verification**

Review the brief. It contains both rules.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T12: \"yes\". The build starts in worktree `../specx-ROOT-T12`.
- 2026-11-19: the builder committed 3580f98. The independent review found a medium issue in the assumptions bullet and a low one in the kill rule. The fix is 153e5e5, and the re-review passed ([report](_reviews/2026-11-19-ROOT-T12.md)). The delivery branch merged the task.
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#9](https://github.com/WIRIN-prod/specx/pull/9). CI passed.

### ROOT-T13: Ask for a branch only when several exist; commit the rule files

- **Status:** done
- **Type:** bug
- **Why:** ROOT-T5 findings F9 and F10. Execute asked for a main branch that was the only branch, and it left rule files uncommitted.
- **Done when:** Execute asks for the main branch only when more than one exists, and commits every rule file it changed, as ROOT-D36 decides.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T12
- **Covers:** None: bug fix.
- **Decisions:** ROOT-D36
- **Files:** `plugins/specx/skills/execute/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is two steps
- **Branch / worktree / PR:** `specx/ROOT-T13` / `../specx-ROOT-T13` / [#10](https://github.com/WIRIN-prod/specx/pull/10)
- **Assumptions:** None yet.

**Steps**

1. Skip the branch question when one main branch exists.
2. Add `CLAUDE.md`, `AGENTS.md`, and the rule files to the delivery commit, as ROOT-D36 decides.
3. Bump the plugin version.

**Verification**

Run execute on a copy with one branch. It does not ask. The commit lists the rule files.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T13: \"yes\". The build starts in worktree `../specx-ROOT-T13`.
- 2026-11-19: the builder committed d44424f. The independent review passed with notes. Open for the user: whether a staged `CLAUDE.md` or `AGENTS.md` may hold unrelated user edits. Also open: the undefined terms and the paragraph length ([report](_reviews/2026-11-19-ROOT-T13.md)).
- 2026-11-19: the user approved the merge of the pull request: \"You decide and do it\". The fixes are in f87f248 and passed review round 3. Open for the user: what execute does when zero candidate main branches exist.
- 2026-11-19: the pull request merged as [#10](https://github.com/WIRIN-prod/specx/pull/10) at `7163ab1`.

### ROOT-T14: Block pattern kills in SpecX worktrees

- **Status:** done
- **Type:** feature
- **Why:** ROOT-T5 finding F18. A pattern kill stopped services outside the task.
- **Done when:** The guard hook denies `pkill` and `killall` inside SpecX worktrees, and its tests cover the rule.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T12
- **Covers:** ROOT-R11 for the guard test.
- **Decisions:** ROOT-D42
- **Files:** `plugins/specx/hooks/guard.py`, `plugins/specx/hooks/guard_test.py`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** mid, because the guard needs a test for each case
- **Branch / worktree / PR:** `specx/ROOT-T14` / `../specx-ROOT-T14` / [#11](https://github.com/WIRIN-prod/specx/pull/11)
- **Assumptions:** Linked-worktree detection compares the git directory with the common directory, resolved with realpath (git 2.31 is not required). The rule also denies `pkill` inside quoted text; the guard header already notes this false positive.

**Steps**

1. Deny `pkill` and `killall` inside a SpecX worktree, and print the reason.
2. Add tests for the allowed and denied cases.
3. Bump the plugin version.

**Verification**

Run `python3 plugins/specx/hooks/guard_test.py`. Every case passes.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T14: \"yes\". The build starts in worktree `../specx-ROOT-T14`.
- 2026-11-19: the builder committed d71bdf2. The independent review passed with notes ([report](_reviews/2026-11-19-ROOT-T14.md)).
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#11](https://github.com/WIRIN-prod/specx/pull/11). CI passed.

### ROOT-T15: Record delegated choices

- **Status:** done
- **Type:** feature
- **Why:** ROOT-T5 finding F3. No rule says how the agent records a choice the user delegates.
- **Done when:** The rules record each delegated choice with the user's words, the date, and the agent's choice, as ROOT-D35 decides.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T14
- **Covers:** ROOT-R2 for the decision path.
- **Decisions:** ROOT-D35
- **Files:** `plugins/specx/templates/RULES.md`, `specx/RULES.md`, `CLAUDE.md`, `AGENTS.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the rule is one addition
- **Branch / worktree / PR:** `specx/ROOT-T15` / `../specx-ROOT-T15` / [#12](https://github.com/WIRIN-prod/specx/pull/12)
- **Assumptions:** None yet.

**Steps**

1. Add rule 11 as ROOT-D35 decides.
2. Copy the rule to the four copies, as ROOT-T8 did.
3. Bump the plugin version.

**Verification**

Run the rule check from ROOT-T8. The four copies match.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T15: \"yes\". The build starts in worktree `../specx-ROOT-T15`.
- 2026-11-19: the builder committed 33ee833. The independent review found a medium issue (rule 1) and a low one (rendering). The fixes are a56b2bd and 4c0edf8. The re-review passed ([report](_reviews/2026-11-19-ROOT-T15.md)). Open for the user: records go in the task Assumptions (builder choice; please confirm).
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#12](https://github.com/WIRIN-prod/specx/pull/12). CI passed.

### ROOT-T16: Place milestones in the root spec

- **Status:** done
- **Type:** chore
- **Why:** ROOT-T5 finding F4. A milestone has no place before its phase spec exists.
- **Done when:** Plan writes each first-phase milestone in a Milestones table in the root spec, with its goal and done-when line, and the template has the table, as ROOT-D37 decides (option A, as amended on 2026-11-19).
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T15
- **Covers:** None: plan step text.
- **Decisions:** ROOT-D37
- **Files:** `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/templates/specx/spec.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is one step
- **Branch / worktree / PR:** `specx/ROOT-T16` / `../specx-ROOT-T16` / [#13](https://github.com/WIRIN-prod/specx/pull/13)
- **Assumptions:** None yet.

**Steps**

1. In plan step 2, write each first-phase milestone as a row in the root spec's Milestones table, with its ID, phase, goal, done-when line, and status.
2. In the root spec template, add a Milestones table after the Children table, and state that it holds the first-phase milestones. Change the Children comment so that it says the table holds phases only.
3. Bump the plugin version.

**Verification**

Review plan step 2 and the template. Both name the Milestones table and its columns.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T16: \"yes\". The build starts in worktree `../specx-ROOT-T16`.
- 2026-11-19: the builder committed 0139f49. The independent review failed. The Children table has no goal or done-when columns, and the template and the root spec do not define them. Fixing this changes the format of the root spec and the template, which are outside the approved Files. Open for the user: the format of milestone rows (see STATUS.md). ([report](_reviews/2026-11-19-ROOT-T16.md) not written yet.)
- 2026-11-19: the user chose option A for the milestone rows: \"Choose option A\". The Children table has no goal or done-when columns, so the task now uses a separate Milestones table. The template is added to Files. The task is back in progress for the same worktree and branch.
- 2026-11-19: the builder committed 3fd97a3 and 6e50c2d. The version is 0.5.13 (3f5f2ac). The review found two open points for the user: which copy is the record for milestones (plan section 6 and the root table), and the meaning of "first-phase" ([report](_reviews/2026-11-19-ROOT-T16.md)).
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#13](https://github.com/WIRIN-prod/specx/pull/13). CI passed. The user did not answer the two open points; they stay open.

### ROOT-T17: Make rule 10 hold for long requirements

- **Status:** done
- **Type:** chore
- **Why:** ROOT-T5 findings F5 and F13. Long EARS sentences break rule 10, and some sentences join two instructions.
- **Done when:** Rule 10 gives the limit for EARS sentences, and its sentences hold one instruction each, as ROOT-D38 and ROOT-D39 decide.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T16
- **Covers:** ROOT-R2 for the rule text.
- **Decisions:** ROOT-D38, ROOT-D39
- **Files:** `plugins/specx/templates/RULES.md`, `specx/RULES.md`, `CLAUDE.md`, `AGENTS.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the rule text is short
- **Branch / worktree / PR:** `specx/ROOT-T17` / `../specx-ROOT-T17` / [#14](https://github.com/WIRIN-prod/specx/pull/14)
- **Assumptions:** None yet.

**Steps**

1. Apply ROOT-D38 to the EARS rule.
2. Apply ROOT-D39 to rule 10's sentences.
3. Copy the rule to the four copies. Bump the plugin version.

**Verification**

Run the rule check from ROOT-T8. The four copies match.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T17: \"yes\". The build starts in worktree `../specx-ROOT-T17`.
- 2026-11-19: the builder committed 47ccfda. The independent review passed with notes ([report](_reviews/2026-11-19-ROOT-T17.md)). Open: the root spec section 10 still quotes the old rule 10 wording.
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#14](https://github.com/WIRIN-prod/specx/pull/14). CI passed.

### ROOT-T18: Stop plan from filling in behavior

- **Status:** done
- **Type:** bug
- **Why:** ROOT-T5 finding F6. Plan wrote five behaviors into a spec before the user answered.
- **Done when:** Plan asks before it writes any behavior, and writes only the answers the user gives.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T17
- **Covers:** ROOT-R3 for the question rule.
- **Decisions:** None: the rule already forbids it (rule 4).
- **Files:** `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is one step
- **Branch / worktree / PR:** `specx/ROOT-T18` / `../specx-ROOT-T18` / [#15](https://github.com/WIRIN-prod/specx/pull/15)
- **Assumptions:** None yet.

**Steps**

1. Add to plan step 3: ask about each behavior before writing it.
2. Bump the plugin version.

**Verification**

Review plan step 3. It names the question step.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T18: \"yes\". The build starts in worktree `../specx-ROOT-T18`.
- 2026-11-19: the builder committed ae1f80e. The independent review passed with notes ([report](_reviews/2026-11-19-ROOT-T18.md)). Open: other plan steps can still fill in behavior (the checklist and "fix what fails"); these need a follow-up task.
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#15](https://github.com/WIRIN-prod/specx/pull/15). CI passed.

### ROOT-T19: Group questions into rounds

- **Status:** done
- **Type:** chore
- **Why:** ROOT-T5 finding F7. Plan and explore asked questions in many small rounds.
- **Done when:** Plan and explore group independent questions into one round, as ROOT-D41 decides.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T18
- **Covers:** None: skill text.
- **Decisions:** ROOT-D41
- **Files:** `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/skills/explore/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is one rule per skill
- **Branch / worktree / PR:** `specx/ROOT-T19` / `../specx-ROOT-T19` / [#16](https://github.com/WIRIN-prod/specx/pull/16)
- **Assumptions:** None yet.

**Steps**

1. Add the round rule to plan and explore, as ROOT-D41 decides.
2. Bump the plugin version.

**Verification**

Review both skill files. Each names the round limit.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T19: \"yes\". The build starts in worktree `../specx-ROOT-T19`.
- 2026-11-19: the builder committed f74ddb4. The independent review passed with notes ([report](_reviews/2026-11-19-ROOT-T19.md)). Open for the user: rule 1 in the rules files still says "small batches".
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#16](https://github.com/WIRIN-prod/specx/pull/16). CI passed.

### ROOT-T20: Use the installed version when a lookup times out

- **Status:** done
- **Type:** chore
- **Why:** ROOT-T5 finding F8. A package lookup timed out for a large package.
- **Done when:** Plan uses the installed tool version when a lookup times out, and records it, as ROOT-D40 decides.
- **Milestone:** —
- **Parent:** None
- **Depends on:** ROOT-T19
- **Covers:** None: skill text.
- **Decisions:** ROOT-D40
- **Files:** `plugins/specx/skills/plan/SKILL.md`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is one step
- **Branch / worktree / PR:** `specx/ROOT-T20` / `../specx-ROOT-T20` / [#17](https://github.com/WIRIN-prod/specx/pull/17)
- **Assumptions:** None yet.

**Steps**

1. Add the timeout fallback to plan step 4, as ROOT-D40 decides.
2. Bump the plugin version.

**Verification**

Review plan step 4. It names the fallback.

**Log**

- 2026-11-18: created from the ROOT-T5 findings report.
- 2026-11-18: the user approved the task list: \"yes\".
- 2026-11-19: the user approved the preview of ROOT-T20: \"yes\". The build starts in worktree `../specx-ROOT-T20`.
- 2026-11-19: the builder committed 88cadcb. The independent review passed with notes ([report](_reviews/2026-11-19-ROOT-T20.md)). Open for the user: the timeout length, and what counts as a timeout. The pull request waits for that answer.
- 2026-11-19: the user chose option A, \"Pick A\": use the tool's own default timeout. The wording now names the installed tool and the spec. The review report is [here](_reviews/2026-11-19-ROOT-T20.md).
- 2026-11-19: the user approved the pull request: \"yes\". It merged as [#17](https://github.com/WIRIN-prod/specx/pull/17). CI passed.


### ROOT-T21: Keep task worktrees in `.specx` and remove them when done

- **Status:** done
- **Type:** chore
- **Why:** The user asked that task worktrees stay in the project, under a dot folder, and are removed when the task is complete. Earlier worktrees stayed next to the repository and were never removed.
- **Done when:** Execute creates each worktree at `.specx/<task-id>`, adds `.specx/` to `.gitignore`, and removes the worktree after the user says the task is complete.
- **Milestone:** —
- **Parent:** None
- **Depends on:** None
- **Covers:** None: skill text.
- **Decisions:** ROOT-D59
- **Files:** `plugins/specx/skills/specx/SKILL.md`, `specx/rewrite/spec.md`, `specx/spec.md`, `specx/TASKS.md`, `specx/STATUS.md`, `.gitignore`, `plugins/specx/.claude-plugin/plugin.json`
- **Model:** small, because the change is skill text and one ignore line
- **Branch / worktree / PR:** — / main checkout / — (edited in place, not committed)
- **Assumptions:** Execute adds `.specx/` to `.gitignore` when it is missing. A worktree inside the repository shows as an untracked folder otherwise.

**Steps**

1. Change execute step 3 to create the worktree at `.specx/<task-id>`.
2. Add the `.specx/` line to `.gitignore` when it is missing.
3. Add execute step 9: remove the worktree after the user says the task is complete.
4. Bump the plugin version to 1.0.2.

- 2026-12-02: the user said: "these need a change the specx folder should be created in the same codebase folder under a . folder which can them be deleted ones it is completed instead of creating them and never cleaning them up". The agent recorded this as ROOT-D59.

## 10. Write in Simplified Technical English

- Write all new and changed text in SpecX documents in ASD-STE100 Simplified Technical English. This includes specs, `TASKS.md`, `STATUS.md`, review reports, and these rules. Old text changes only when you edit it.
- Write one instruction in each sentence. Use the imperative for instructions.
- Use not more than 20 words in a procedural sentence and not more than 25 words in a descriptive sentence.
- Use the active voice and simple verb tenses.
- Use not more than six sentences in a paragraph.
- Use approved STE words with their approved meanings when you know them. Use technical names and technical verbs when necessary, for example `FastAPI`, `endpoint`, and `deploy`.
- Write text in table cells in STE. Do not change table structure, code, commands, paths, or the user's quoted words to obey this rule.
- EARS keywords (`THE SYSTEM SHALL`, `WHEN`, `WHILE`, `WHERE`, `IF`, `THEN`) are technical terms. Use them in requirements.
```

**Steps**

1. Add the rule text to `plugins/specx/templates/RULES.md`, then copy the rules to `specx/RULES.md` and to the marked sections of `CLAUDE.md` and `AGENTS.md`.
2. In `/specx:review`, add a check: new or changed text in `specx/` that breaks rule 10 is a low finding, with the sentence and the part of the rule it breaks.
3. Add one line to the README about rule 10. Bump the plugin to 0.5.4.
4. Review fixes (F3, F4): add the missing README line for rule 9, so the README numbers agree with the rules. In `/specx:review`, report writing breaks as one low finding for each file, with the list of sentences. In the plan build-ready check (step 5), add an item for rule 10.

**Verification**

- The CI rules check passes: all four copies are the same.
- `claude plugin validate plugins/specx` passes.

**Log**

- 2026-11-08: created after the user asked for the rule: "make these change".
- 2026-11-08: the user approved spec version 12, the rule text, and starting T8: "Yes approve, start T8".
- 2026-11-08: The start point is `767e17c`. The main session built T8 in worktree `specx-ROOT-T8` with a scope file, because this spec fixes the rule text. The CI rules check (run locally), `guard_test.py`, and `claude plugin validate plugins/specx` passed. The plugin version is 0.5.4.
- 2026-11-08: An independent agent reviewed T8: [2026-11-08-ROOT-T8.md](_reviews/2026-11-08-ROOT-T8.md). It found no critical or high findings, one medium finding, and three low findings. The main session corrected F2 in its own record lines.
- 2026-11-08: For F1, the user chose "Cells in STE, EARS allowed (Recommended)". For F3 and F4, the user chose to fix both. This changes the approved rule text, so the spec is now version 13 and needs approval again.
- 2026-11-08: The main session applied F1, F3, and F4 in worktree `specx-ROOT-T8`. The CI rules check (run locally) passed and confirmed that the rule text agrees with this spec. `guard_test.py` and `claude plugin validate plugins/specx` passed. No independent agent reviewed these fixes again.
- 2026-11-08: CI passed. The user approved PR #5 and spec version 13: "Yes approve". GitHub merged it as `8da17dc`.

## 11. Open questions

- Plugin skills locate templates through `${CLAUDE_PLUGIN_ROOT}`; this has not been verified in a live session.
- The guard hook has been tested by running it directly, not yet inside a live Claude Code session or subagent.

## 12. Change log

| Version | Date | Change | Approved by |
|---|---|---|---|
| 1 | 2026-10-26 | Three commands, rules everywhere (ROOT-D1 to D9) | user |
| 2 | 2026-10-26 | Plugin-only (ROOT-D10) | user |
| 3 | 2026-10-26 | Spec tree with one standard `spec.md` per folder (ROOT-D11) | user |
| 4 | 2026-10-26 | Specs are complete specifications and technical plans with a build-ready check, not code (ROOT-D12, ROOT-D13) | user |
| 5 | 2026-10-27 | Align workflows with agent-skills, add user-approved quality-gate handling and keep three commands (ROOT-D14) | superseded by v6 before separate approval |
| 6 | 2026-10-29 | Add the approved Explore pre-planning command (ROOT-D15 to D18) | user |
| 7 | 2026-10-29 | Resolve Explore handling of sensitive repository evidence (ROOT-D19) | user |
| 8 | 2026-10-29 | Resolve three-versus-four command descriptions (ROOT-D20) | user |
| 9 | 2026-11-03 | Framework, phased delivery, risk-sorted decisions, preview, demo, status, independent review, guard hook (ROOT-D21 to D25) | user |
| 10 | 2026-11-05 | Fixes from independent review; ROOT-D26 to D29 | user |
| 11 | 2026-11-07 | Launch work: guard without `python3`, sample run, README, release (ROOT-D30 to D33) | user |
| 12 | 2026-11-08 | Rule 10: write SpecX documents in ASD-STE100 (ROOT-D34, ROOT-T8) | user |
| 13 | 2026-11-08 | Rule 10: text in table cells follows STE; EARS keywords are technical terms (review F1) | user |
| 14 | 2026-11-18 | Fixes from the ROOT-T5 findings: decisions ROOT-D35 to D42, tasks ROOT-T9 to T20 | user, "yes" |
| 15 | 2026-12-02 | Task worktrees move to `.specx/<task-id>` and are removed when complete (ROOT-D59, ROOT-T21) | user, "the specx folder should be created in the same codebase folder" |
| 16 | 2026-12-04 | Board phase BOARD added to the Milestones table, with ROOT-D60 to ROOT-D64 | user, "approved" |
| 17 | 2026-12-04 | ROOT-P1 (SpecX rewrite) added to the Milestones table as approved, by /specx:init | user, "Yes, add it as approved (Recommended)" |

- 2026-10-29: implemented Explore and synchronized the four-command docs; redaction/read-only review and structural validations passed, including manifest JSON, skill inventory/frontmatter, synchronized rules, docs, and spec/task consistency. No project test suite was run.
