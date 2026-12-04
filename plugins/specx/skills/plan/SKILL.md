---
name: plan
description: Write one build-ready feature spec for one phase in the .specx App Router tree, with its tasks in tasks.json, for the user to approve. Use for /specx:plan.
---

# SpecX plan

Plan writes one spec for one phase. It writes no application code. It follows `references/planning-standards.md`.

## Steps

1. Read `.specx/RULES.md`. If it is missing, run `/specx:init` first and stop.
2. Read `.specx/spec.md` and each parent `spec.md` down to the target folder.
   - The target folder follows the App Router rule: one feature, one folder, one `spec.md`.
   - Ask the user for the folder if it is not clear. Never overwrite an existing `spec.md`.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`.
   - If it exits with status 1, show the error. Stop.
   - Read the `question_level` line. It does not remove a big choice.
4. Read the code the phase touches. Record each finding as `path:line` in the spec's Current state.
5. List the open decisions. Group them in rounds of up to four. Ask the user. Stop until the user answers each one.
   - Include the security level (OWASP ASVS version and level) in the decisions.
   - Include each binding quality gate and its failure policy in the decisions.
   - Include the behavior-change test method in the decisions, unless the spec already records one.
6. Collect the small choices on one defaults sheet. Show it. Nothing on it applies until the user replies.
7. Log each implementation detail in the task's Assumptions, with its reason.
8. Copy `.specx/_templates/spec.md` to the target `spec.md`. Fill every section in order. Write `None: <reason>` where a section does not apply.
9. Write each requirement in EARS with an ID `<SPEC>-R#`. Write each criterion with an ID `<SPEC>-AC#`.
10. Write each task into `.specx/tasks.json` with status `draft`. Set `spec` to the spec path. Set `files`, `depends_on`, and `milestone`.
11. Run `specx.py validate`. Fix every problem it reports. Then run `specx.py render`.
12. Update `.specx/STATUS.md` with the new spec and its open decisions.
13. Show the spec and its open decisions to the user. Keep the status `draft`.
14. Change the status to `approved` only after the user approves this exact version. Approval lets `/specx:execute` build its tasks.

## Rules for plan

- Plan never answers a decision for the user.
- Plan writes the spec format from the template. Do not invent sections.
- Every task names files. Tasks without a dependency between them never share a file.
