# Review templates

## Task review report

File: `.specx/_reviews/<YYYY-MM-DD>-<TASK-ID>.md`. Write it in ASD-STE100.

```markdown
# Review: <TASK-ID> <title>

Date: <YYYY-MM-DD>. Commit: <hash>. Branch: specx/<TASK-ID>. Reviewer: standalone verifier.
Result: PASS | FAIL | BLOCKED.

## Scope
- Files changed: <count>. Outside Files list: <none, or each path>.

## Test cases
| Case | Requirement | Command | Exit code | Result |
|---|---|---|---|---|
| <case> | <ID> | `<command>` | <code> | PASS / FAIL / BLOCKED |

## Failures
- <case>: <file>:<line>. <What the output shows, in one line.>

## Security checks
| Check | Spec requirement | Command or method | Result |
|---|---|---|---|

## Not checked
- <Each required check that did not run, and the reason.>
```

## Milestone review report

File: `.specx/_reviews/<YYYY-MM-DD>-<MILESTONE-ID>.md`.

```markdown
# Milestone review: <MILESTONE-ID> <goal>

Done when: <the observable condition from the spec>.
Result: PASS | FAIL | BLOCKED. Independent: yes | no (reason).

## End-to-end flows
| Flow | Acceptance ID | Command | Exit code | Result | Evidence |
|---|---|---|---|---|---|

## Findings (code review)
| Severity | File:line | Finding | Suggested change |
|---|---|---|---|

## Not checked
- <Each item.>
```

Severity words: `blocker` (the code breaks the spec or health), `major` (a defect a user will meet), `minor` (an improvement that does not block), `nit` (optional style).
