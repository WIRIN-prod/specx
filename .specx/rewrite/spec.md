---
id: ROOT-P1
title: SpecX rewrite: plan, execute, verify
status: approved
version: 11
parent: ROOT
depends_on: [ROOT-D43, ROOT-D44, ROOT-D45, ROOT-D46]
---

# ROOT-P1: SpecX rewrite: plan, execute, verify

This phase replaces the current SpecX workflow. The new workflow has three commands: `plan`, `execute`, and `verify`. The current root spec and decisions remain the record of the old design.

## 1. Overview

SpecX helps a user build software with AI agents. The user makes the decisions. The agents do the work.

The old design asks the user many questions. Strong models answer most of them correctly without help. This rewrite asks only the questions that the chosen question level requires.

The rewrite uses an advisor pattern. A planning model writes the plan. A lower-tier model executes the plan. A verifier judges the result. The user chooses each model in a setting.

## 2. Commands

SpecX has three commands.

- `/specx:plan` reads the request and the repository. It writes the phase plan. It asks questions only at the chosen question level.
- `/specx:execute` runs one task from the plan. It uses the executor model. It stops at each gate.
- `/specx:verify` checks one finished task. It uses the verifier model. It never edits the code.

The command `explore` is removed. The skill names `explore`, `plan`, `execute`, and `review` are removed. Existing projects get a migration note in the README.

## 3. Question levels

A setting named `question_level` controls how many questions the plan asks. It has three values.

| Level | Asks the user about | Agent decides and logs |
|---|---|---|
| minimal | product behavior, scope, and data storage | architecture, security, stack, packages, tests, CI, deployment |
| balanced | product behavior, scope, architecture, data storage, security | stack, packages, tests, CI, deployment |
| full | every big choice in the current rules | only implementation details |

- The default value is `balanced`.
- When the agent decides a choice, it writes the choice in the task's **Assumptions** with its reason.
- The plan shows every assumption at the demo. The user can change any of them.
- Questions that remain open stop the work until the user answers them.
- Questions are grouped in rounds of up to four, as the current rules require.

## 4. Model roles

A setting named `models` sets one model for each role.

| Role | Default | Used by |
|---|---|---|
| planner | the session model | `plan` |
| executor | a lower-tier model | `execute` |
| verifier | a lower-tier model | `verify` |

- The planner writes the plan and its tasks. It does not write production code.
- The executor writes code for one task only.
- The verifier reads the result. It checks it against the task's checks. It never changes the code.
- The verifier must be a different agent from the executor.
- The verifier starts with no context from the planner or the executor.
- Each role may use a different model from the other roles.
- The user chooses each model. Where the user allows it, the agent chooses the model for a role.
- When SpecX initializes, the user chooses a model for each role. The choice is saved in the project.

## 5. Plan format

The plan keeps the spec-folder tree from the current design. Each phase has one `spec.md` in its folder. The child folders hold features.

Each `spec.md` contains these parts, in this order.

1. Front matter with `id`, `title`, `status`, `version`, `parent`, and `depends_on`.
2. Overview: what the phase does.
3. Technical design: the components, the data, the interfaces, and the libraries with exact versions.
4. Behavior: each rule as an EARS requirement, with exact error bodies and status codes.
5. Checks: each check with its command and its expected result.
6. Tasks: each task with its ID, its files, its checks, and its model role.
7. Assumptions: each logged choice with its reason.

All new plan text follows ASD-STE100, as rule 10 requires.

- The plan uses short sentences. A procedural sentence has at most 20 words.
- A descriptive sentence has at most 25 words.
- Each sentence has one instruction.
- Each requirement uses THE SYSTEM SHALL, WHEN, WHILE, WHERE, IF, or THEN.

## 6. Coding guidance

Every executor and verifier prompt includes a fixed coding guide. The guide sets how code is written. The guide is based on the ponytail rules.

- Write the smallest change that solves the whole task.
- Reuse code that already exists in the project.
- Use the standard library before a new dependency.
- Do not add an abstraction, an option, or a feature that the plan does not name.
- Comment only the reason that the code cannot show.
- Each new branch, loop, or parser has one test.
- A shortcut with a known limit has a comment: `shortcut: <limit>, <when to upgrade>`.
- Keep validation at each trust boundary. Keep error handling that prevents data loss.

The guide is a copy of the ponytail skill text. The ponytail project is licensed under the MIT License, Copyright (c) 2026 DietrichGebert. The copy keeps that license notice in a `NOTICE` file in the plugin.

The guide is a file in the plugin. The planner, executor, and verifier all read it.

## 7. Verification

The verifier works in four steps. The method follows the Anthropic article on migrating an API to Rust, where verifiers judge the work.

1. The verifier reads the plan for the task. It reads no other context from the planner or the executor.
2. The verifier validates each test case. A test case must trace to a requirement in the plan. A test case that does not trace fails validation.
3. The verifier runs all validated test cases in a standalone agent. That agent starts with no context from the planner or the executor.
4. The verifier reports PASS or FAIL. A FAIL names the failing test case, the file, and the line.

- A fix needs a new test that fails on the old code and passes on the new code.
- A FAIL returns the task to the executor. A PASS allows the demo.
- Each recurring error is recorded as a rule, a test, or a lint, so the same error does not return.

## 8. Guard hook

The guard hook stays. It keeps the current rules.

- It denies edits outside the task's scope file.
- It asks before a merge or a history rewrite.
- It denies `pkill` and `killall` in linked SpecX worktrees.

The hook is checked by `guard_test.py` in CI, as today.

## 9. Migration

- The plugin version becomes 1.0.0. The version change is a major change, because the commands change.
- The README is rewritten for the three commands.
- The `specx/` record of this repository is migrated after the rewrite is approved. Its decisions keep their IDs.

## 10. Open questions

Answers from the user, 2026-12-02:

1. Copy the ponytail text into SpecX. Answered in section 6.
3. The verifier validates the test cases, then runs them all in a standalone agent with no context from the planner or the executor. Answered in section 7.
4. The user chooses each model, or the agent chooses where the user allows it. Answered in section 4. The default model names stay open until the user names them.

2. `minimal` asks about data storage. Answered in section 3, 2026-12-02.
4a. The user chooses the model for each role when SpecX initializes. Answered in section 4, 2026-12-02.

No open questions remain in this spec.

## 11. Tasks

The user approved the task list and every milestone, 2026-12-02. The tasks below are `todo`.

| ID | Milestone | Goal | Status |
|---|---|---|---|
| ROOT-P1-M1 | 1 | Read the question level and model settings | todo |
| ROOT-P1-M2 | 2 | Add the coding guide and its NOTICE file | todo |
| ROOT-P1-M3 | 3 | Write the `plan` command and the plan template | todo |
| ROOT-P1-M4 | 4 | Write the `execute` command for one task | todo |
| ROOT-P1-M5 | 5 | Write the `verify` command with the standalone agent | todo |
| ROOT-P1-M6 | 6 | Write `specx init`: the user chooses the model for each role and saves `specx/settings.json` | todo |
| ROOT-P1-M7 | 7 | Remove the old commands, migrate, and release 1.0.0 | done |
| ROOT-P1-M8 | 8 | Merge the skills into one skill file, keep the slash commands, and add install steps | todo |

### Milestone 1 detail: ROOT-P1-M1

- **Scope:** a Python module that reads and checks the SpecX settings file. No skill changes in this milestone.
- **Settings file:** `specx/settings.json` in the project. Init writes it in a later milestone.
- **Keys:**
  - `question_level`: a string. Allowed values: `minimal`, `balanced`, `full`.
  - `models`: an object with three keys: `planner`, `executor`, `verifier`. Each value is a non-empty string. Each key is required. There is no default model.
- **Module:** `plugins/specx/scripts/settings.py`. It uses the standard library only. It provides `load_settings(path)`. It returns an object with `question_level`, `planner`, `executor`, and `verifier`.
- **Errors:** `load_settings` raises `SettingsError` with exactly one of these messages. It runs the checks in the order of the numbered messages.
  1. File missing: `SpecX settings not found at <path>. Run SpecX init.`
  2. Invalid JSON: `SpecX settings are not valid JSON: <parser message>`. A file that is not valid UTF-8 uses this message too, with the decoder message.
  - A path to a directory uses message 1.
  3. Top level is not an object: `SpecX settings must be a JSON object.` Checked before any key.
  4. `models` is not an object: `models must be a JSON object.` Checked before its roles. A missing `models` key counts as a missing object and raises message 4.
  5. Bad level: `question_level must be minimal, balanced, or full.`
  6. Missing model key: `models.<role> is required.`
  7. Non-string model value: `models.<role> must be a string.` Checked before message 8.
  8. Empty model value: `models.<role> must not be empty.`
- **Test:** `plugins/specx/scripts/settings_test.py`, run with `python3 -m unittest`. It has one test per error and one test for a valid file. Each error test fails before the module exists or before the check is added.
- **CI:** the test runs in the existing CI workflow.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 0.5.17 to 0.5.19.
- **Files:** `plugins/specx/scripts/settings.py`, `plugins/specx/scripts/settings_test.py`, `plugins/specx/.claude-plugin/plugin.json`, the CI workflow file.

### Milestone 2 detail: ROOT-P1-M2

- **Scope:** the coding guide and its license notice. No skill changes in this milestone. The planner, executor, and verifier read the guide in later milestones.
- **Source:** the body of the ponytail skill file, `skills/ponytail/SKILL.md`, from the ponytail plugin (MIT License, Copyright (c) 2026 DietrichGebert). The body starts at the line `# Ponytail` and ends at the last line of the file. The front matter is not copied.
- **Guide file:** `plugins/specx/guides/coding.md` (new). It holds the copied body, unchanged, after this first line: `<!-- Copied from the ponytail skill (MIT License). See plugins/specx/NOTICE. -->`
- **Notice file:** `plugins/specx/NOTICE` (new). It holds the MIT License text from the ponytail `LICENSE` file, unchanged.
- **Test:** `plugins/specx/scripts/guide_test.py`, run with `python3 -m unittest`. It has three tests:
  1. The guide file exists.
  2. The guide contains the heading `## The smallest complete change`.
  3. The notice file contains `Copyright (c) 2026 DietrichGebert` and `MIT License`.
- **Check order:** each test fails before its file exists.
- **CI:** one step in `.github/workflows/ci.yml` runs the test, as the milestone 1 step does.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 0.5.19 to 0.5.20.
- **Files:** `plugins/specx/guides/coding.md`, `plugins/specx/NOTICE`, `plugins/specx/scripts/guide_test.py`, `plugins/specx/.claude-plugin/plugin.json`, the CI workflow file.

### Milestone 3 detail: ROOT-P1-M3

- **Scope:** the plan template and the `plan` command. No execution. The old `plan` skill stays until ROOT-P1-M7.
- **Decision ROOT-D56:** the new skill is written to `plugins/specx/skills/plan-v1/SKILL.md`. Its command name is `/specx:plan-v1` until M7 renames it. Reason: the old `plan` skill is still in use.
- **Template:** `plugins/specx/templates/specx/PLAN_TEMPLATE.md` (new). It has the seven parts from section 5 of this spec, in order, with front matter keys `id`, `title`, `status`, `version`, `parent`, `depends_on`.
- **Skill:** the `plan-v1` skill reads `specx/settings.json` with `load_settings`. On `SettingsError` it stops and shows the error text. It asks questions only at the level set by `question_level`, following section 3 of this spec. It writes the plan from the template.
- **Test:** `plugins/specx/scripts/plan_template_test.py`, run with `python3 -m unittest`. It has three tests:
  1. The template has the seven part headings, in order.
  2. The template front matter has the six keys.
  3. No sentence in the template has more than 25 words.
- **Check order:** each test fails before the template exists.
- **CI:** one step in `.github/workflows/ci.yml` runs the test.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 0.5.20 to 0.5.21.
- **Files:** `plugins/specx/templates/specx/PLAN_TEMPLATE.md`, `plugins/specx/skills/plan-v1/SKILL.md`, `plugins/specx/scripts/plan_template_test.py`, `plugins/specx/.claude-plugin/plugin.json`, the CI workflow file.

### Milestone 4 detail: ROOT-P1-M4

- **Scope:** the `execute` command for one task from an approved plan. It builds the task and commits the result on the task branch. It does not verify (milestone 5) and does not merge.
- **Naming:** the skill is `plugins/specx/skills/execute-v1/SKILL.md`, command `/specx:execute-v1`, until milestone 7. This follows ROOT-D56.
- **Steps the skill follows, in order:**
  1. Load the settings with `load_settings`. Use the same command form as `plan-v1`. If the command exits with status 1, show the error text and stop. Read the `executor` value, which is `models.executor`.
  2. Read the task by its ID in the **Tasks** section of the plan's `spec.md`. Its row is in `specx/TASKS.md`. Stop if the status is not `todo` or `in-progress`. Show the reason. Check that the user approved the preview of this task. If the approval is not recorded, stop. Ask the user. Set the task status to `in-progress` in the **Tasks** section of the plan's `spec.md`. Set the task status to `in-progress` in its row in `specx/TASKS.md`. Show the status change to the user.
  3. Create the git worktree `.specx/<task-id>` on the branch `specx/<task-id>`, from the project root. Check that `.gitignore` has the line `.specx/`. If it does not, add the line. Base it on the delivery branch that the user names. Ask the user for the delivery branch if it is not clear.
  4. Start one executor subagent in that worktree. Set its model to the value of `models.executor`. Its prompt holds the task text. Add the task's files list and checks to the prompt. Add the coding guide `${CLAUDE_PLUGIN_ROOT}/guides/coding.md` to the prompt.
  5. Tell the executor to change only the files in the task's files list. If the executor needs another file, tell it to stop. Tell it to report the need. Run `git status --porcelain`. Compare each changed path with the files list. If a changed path is not in the list, stop. Show the reason.
  6. Run each check from the task. Record the exact output of each check. Record the exit code of each check. If a check fails, show its output. Stop. Do not commit.
  7. Stage only the files in the task's files list. Commit them with the task ID first in the message, for example `<task-id>: <task goal>`. Do not push. Do not merge.
  8. Show the commit hash, the check results, and the worktree path to the user. Then wait for the user. Do not start another task.
  9. When the user says the task is complete, run `git worktree remove .specx/<task-id>` from the project root. Do not add `--force`. If the command fails, show its error text and stop. If the `.specx` folder is empty, remove it.
- **Gates:** the skill stops at step 2 when a gate fails, and at step 5 when the file list is broken. Each stop shows the reason.
- **Test:** `plugins/specx/scripts/execute_v1_test.py`, run with `python3 -m unittest`. It has three tests:
  1. The skill file has the eight step headings or numbered steps, in order.
  2. The skill file contains `load_settings`, `models.executor`, and `guides/coding.md`.
  3. The skill file does not contain `gh pr merge` or `git merge`.
- **Check order:** each test fails before the skill exists.
- **CI:** one step in `.github/workflows/ci.yml` runs the test.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 0.5.21 to 0.5.22.
- **Files:** `plugins/specx/skills/execute-v1/SKILL.md`, `plugins/specx/scripts/execute_v1_test.py`, `plugins/specx/.claude-plugin/plugin.json`, the CI workflow file.

### Milestone 5 detail: ROOT-P1-M5

- **Scope:** the `verify` command. It checks one finished task with a standalone verifier. It never changes code and never commits.
- **Naming:** `plugins/specx/skills/verify-v1/SKILL.md`, command `/specx:verify-v1`, until milestone 7. This follows ROOT-D56.
- **Steps, in order:**
  1. Load the settings with `load_settings`. Run this command from the project root:

     ```bash
     python3 -c "import sys; sys.path.insert(0, '${CLAUDE_PLUGIN_ROOT}/scripts'); import settings as s
     try: print(s.load_settings('specx/settings.json'))
     except s.SettingsError as e: print(e, file=sys.stderr); sys.exit(1)"
     ```

     If the command exits with status 1, show its error text.
     If the command exits with status 1, stop.
     Read the `verifier` value in the output. It is `models.verifier`.
  2. Read the task by its ID in the **Tasks** section of the plan's `spec.md`. Its row is in `specx/TASKS.md`. Stop if the status is not `in-progress` or `in-review`. Show the reason. Find the task worktree path. It is `.specx/<task-id>` in the project root.
  3. Read the **Behavior** and **Checks** parts of the plan's `spec.md`. List each test case from the **Checks** part. Find the one requirement in **Behavior** that each test case traces to. If a test case does not trace to one requirement, show each such test case. If a test case does not trace to one requirement, stop.
  4. Start one verifier subagent in a standalone context. Set its model to the value of `models.verifier`. Its prompt holds only the **Behavior** part, the validated test cases, and the worktree path. Do not add any text from the planner or the executor.
  5. Tell the verifier to run every validated test case in the worktree. Tell it to record the exact output and the exit code of each test case. Tell it to never edit a file.
  6. Tell the verifier to report PASS or FAIL for each test case. Tell it to name the test case, the file, and the line of each FAIL.
  7. Show the report to the user. A PASS allows the demo. A FAIL returns the task to the executor. Do not change the task status. Do not commit. Do not merge.
- **Test:** `plugins/specx/scripts/verify_v1_test.py`, run with `python3 -m unittest`. It has three tests:
  1. The skill has the seven step headings or numbered steps, in order.
  2. The skill contains `load_settings`, `models.verifier`, and `standalone`.
  3. The skill does not contain `git commit`, `git merge`, or `gh pr merge`.
- **Check order:** each test fails before the skill exists.
- **CI:** one step in `.github/workflows/ci.yml` runs the test.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 0.5.22 to 0.5.23.
- **Files:** `plugins/specx/skills/verify-v1/SKILL.md`, `plugins/specx/scripts/verify_v1_test.py`, `plugins/specx/.claude-plugin/plugin.json`, the CI workflow file.

### Milestone 6 detail: ROOT-P1-M6

- **Scope:** the `init` command. The user chooses a model for each role and a question level. The command saves `specx/settings.json`. No other files are written.
- **Naming:** `plugins/specx/skills/init/SKILL.md`, command `/specx:init`. No old command uses this name.
- **Steps, in order:**
  1. Check whether `specx/settings.json` exists. If it exists, show its path to the user. Ask the user whether to replace it. Stop if the user does not choose replace.
  2. Ask the user one question round with four questions. Question 1 sets `models.planner`. Question 2 sets `models.executor`. Question 3 sets `models.verifier`. Question 4 sets `question_level`, with the options minimal, balanced (recommended), or full.
  3. Check that each model answer is a non-empty string. If an answer is empty, ask the user again for that answer.
  4. Write `specx/settings.json` with this shape: `{"question_level": <level>, "models": {"planner": <model>, "executor": <model>, "verifier": <model>}}`.
  5. Run `load_settings` on the file with this command, from the project root. If the command exits with status 1, show its error text. Stop.

     ```bash
     python3 -B -c "import sys; sys.path.insert(0, '${CLAUDE_PLUGIN_ROOT}/scripts'); import settings as s
     try: print(s.load_settings('specx/settings.json'))
     except s.SettingsError as e: print(e, file=sys.stderr); sys.exit(1)"
     ```

  6. Show the saved settings to the user. Show the `question_level` value and each value in `models`.
- **Test:** `plugins/specx/scripts/init_test.py`, run with `python3 -m unittest`. It has three tests:
  1. The skill has the six steps, in order.
  2. The skill contains `load_settings`, `models`, `question_level`, and `balanced`.
  3. The skill contains the words `replace` and `specx/settings.json`.
- **Check order:** each test fails before the skill exists.
- **CI:** one step in `.github/workflows/ci.yml` runs the test.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 0.5.23 to 0.5.24.
- **Files:** `plugins/specx/skills/init/SKILL.md`, `plugins/specx/scripts/init_test.py`, `plugins/specx/.claude-plugin/plugin.json`, the CI workflow file.

### Milestone 7 detail: ROOT-P1-M7

- **Scope:** remove the old commands, rename the new skills to their final names, update the README, and set version 1.0.0.
- **Removed:** `plugins/specx/skills/explore/`, `plugins/specx/skills/plan/`, `plugins/specx/skills/execute/`, `plugins/specx/skills/review/`. These are the old commands, removed by ROOT-D45. The directories `plan` and `execute` are reused by the renamed skills.
- **Renamed:** `skills/plan-v1/` to `skills/plan/`, `skills/execute-v1/` to `skills/execute/`, `skills/verify-v1/` to `skills/verify/`. The `name:` in each `SKILL.md` front matter changes to match. Each test file that names an old path changes to the new path.
- **README:** rewritten for the three commands `plan`, `execute`, and `verify`, and for `init`. It has a migration note for projects from version 0.x: run `/specx:init` and then `/specx:plan`.
- **Test:** `plugins/specx/scripts/release_test.py`, run with `python3 -m unittest`. It has three tests:
  1. The directories `explore` and `review` do not exist under `plugins/specx/skills`.
  2. The three new skill directories exist, and each `SKILL.md` front matter `name` matches its directory.
  3. `plugin.json` version is `1.0.0`.
- **Check order:** each test fails before the change is made.
- **CI:** one step in `.github/workflows/ci.yml` runs the test. The earlier steps are updated to the new paths. The skill front matter check runs for `plan`, `execute`, `verify`, and `init`.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 0.5.24 to 1.0.0.
- **Not in this milestone:** the release tag, GitHub release notes, and making the repository public. These need the user's explicit confirmation.

### Milestone 8 detail: ROOT-P1-M8 (packaging, ROOT-D58)

- **Scope:** one self-contained skill file for the whole workflow, the slash commands kept, and an install section. The skill holds all modes. It refers to no other file in the repository.
- **Skill file:** `plugins/specx/skills/specx/SKILL.md` (new, the single source). It has these sections, in order:
  1. Overview: what SpecX does, and that the user decides and the agent executes.
  2. Install: how to install the skill with `npx skills add WIRIN-prod/specx --skill specx`, and how to install the plugin with `/plugin marketplace add WIRIN-prod/specx` and `/plugin install specx@specx-marketplace`. For the plugin, the agent adds or installs it from this repository when the user asks.
  3. Settings: a shell command that reads `specx/settings.json`, checks it, and prints its values or its error text. The command is the inline Python from the current `settings.py`, with the same messages.
  4. Init: the six steps of the milestone 6 init detail.
  5. Plan: thirteen steps in four parts: read the rules, load the settings, ask the questions, write the plan. It uses the template in section 7.
  6. Execute: the eight steps of the milestone 4 execute detail.
  7. Plan template: the template from `plugins/specx/templates/specx/PLAN_TEMPLATE.md`, copied in full.
  8. Verify: the seven steps of the milestone 5 verify detail.
  9. Coding guide: the ponytail text from `plugins/specx/guides/coding.md`, copied in full, with its MIT notice line.
- **Slash commands:** the plugin keeps `/specx:plan`, `/specx:execute`, `/specx:verify`, and `/specx:init`. Each is a file in `plugins/specx/commands/`. Each file tells the agent to follow the matching section of the specx skill in this plugin, `plugins/specx/skills/specx/SKILL.md`, and it passes `$ARGUMENTS` to that section.
- **Removed:** `plugins/specx/skills/`, `plugins/specx/guides/`, `plugins/specx/scripts/settings.py`, `plugins/specx/templates/specx/PLAN_TEMPLATE.md`. Their content moves into `skills/specx/SKILL.md`. The tests move to check the single file.
- **Plugin manifest:** `plugins/specx/.claude-plugin/plugin.json` moves from 1.0.0 to 1.0.1. `npx skills` finds the skill at `plugins/specx/skills/specx`.
- **Tests:** `plugins/specx/scripts/specx_skill_test.py`, run with `python3 -m unittest`. It has four tests:
  1. The skill file has the nine section headings, in order.
  2. The skill file contains none of these strings: `plugins/`, `${CLAUDE_PLUGIN_ROOT}`, `skills/`, `settings.py`, `templates/`, `guides/`.
  3. The settings shell command in the skill runs against a valid file and prints the values, and against an invalid file and exits with status 1 and the error text.
  4. The skill file has no sentence with more than 25 words. Each step line in sections 3, 4, 5, 6, and 8 has no " and " and no " then ". Each such step line has at most one sentence. A sentence ends with "." followed by a space or the line end. Code spans are ignored. The word THEN appears only in an EARS requirement.
- **CI:** one step in `.github/workflows/ci.yml` runs the test. The old tests for removed files are removed, and their CI steps are removed with them.
- **Version:** `plugins/specx/.claude-plugin/plugin.json` moves from 1.0.0 to 1.0.1.
- **Note:** the tag `v1.0.0` already exists. The release of this change is a new tag, and it is not made without the user's confirmation.
- **Files:** `plugins/specx/skills/specx/SKILL.md`, `plugins/specx/commands/plan.md`, `plugins/specx/commands/execute.md`, `plugins/specx/commands/verify.md`, `plugins/specx/commands/init.md`, `plugins/specx/scripts/specx_skill_test.py`, `plugins/specx/.claude-plugin/plugin.json`, `.github/workflows/ci.yml`, and the removed files listed above.
- **Files:** the four removed directories, the three renamed directories, `plugins/specx/scripts/*_test.py` path updates, `README.md`, `plugins/specx/scripts/release_test.py`, `plugins/specx/.claude-plugin/plugin.json`, the CI workflow file, `plugins/specx/templates/RULES.md`, `specx/RULES.md`, `plugins/specx/templates/specx/spec.md`.

Each milestone ends with a preview before its build and a demo after it. Each demo is reviewed by an independent agent. Each milestone is merged only after the user approves its pull request.
