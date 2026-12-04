---
name: plan
description: Write one build-ready feature spec for one phase in the .specx App Router tree, with its tasks in tasks.json, for the user to approve. Use for /specx:plan.
---

# SpecX plan

Plan writes one spec for one phase. It writes no application code. Its method is in `references/planning-standards.md`. Read that file before you write the spec.

## Steps

1. Read `.specx/RULES.md`. If it is missing, run `/specx:init` first and stop.
2. Read `.specx/spec.md` and each parent `spec.md` down to the target folder.
   - The target folder follows the App Router rule: one feature, one folder, one `spec.md`.
   - Ask the user for the folder if it is not clear. Never overwrite an existing `spec.md`.
3. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`. Stop if it exits with status 1.
4. Frame the outcome in three sentences: user, change, observable result (planning section 1).
5. Read the code the phase touches. Record each finding as `path:line` in Current state (section 2).
6. List every big choice as an open decision with options and trade-offs (section 3). Ask the user in rounds of up to four. Stop until each answer arrives.
   - Include the ASVS version and level in the decisions.
   - Include each binding quality gate and its failure policy in the decisions.
   - Include the behavior-change test method in the decisions, unless the spec records one.
7. Collect the small choices on one defaults sheet. Show it. Nothing on it applies until the user replies.
8. Write requirements in EARS with numbers, and acceptance criteria with concrete values and design techniques (sections 4 and 5).
9. Write the contracts, the error catalog, the data model, and the failure paths (sections 6 and 7).
10. Write the threat model and the test strategy (section 8). Each threat has a mitigation and a test.
11. Decompose into tasks with files, dependencies, steps, verification, and a done-when (sections 9 and 10).
12. Copy `.specx/_templates/spec.md` to the target `spec.md`. Fill every section in order. Write `None: <reason>` where a section does not apply.
13. Write the tasks into `.specx/tasks.json` with status `draft`. Run `specx.py validate`. Fix every problem it reports. Run `specx.py render`.
14. Work through the approval checklist (section 13). Fix each failing item.
15. Update `.specx/STATUS.md` with the new spec and its open decisions.
16. Show the spec and its open decisions to the user. Keep the status `draft`.
17. Change the status to `approved` only after the user approves this exact version. Approval lets `/specx:execute` build its tasks.

## Rules for plan

- Plan never answers a decision for the user.
- Plan never writes a behavior, a status code, a message, or a library version that the spec does not decide. It asks.
- Every task names its files. Tasks without a dependency between them never share a file.
