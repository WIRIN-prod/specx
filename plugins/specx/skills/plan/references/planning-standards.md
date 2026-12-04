# Planning standards

This file tells the planner how to write a plan that a smaller model can build. It combines the practices below. Each source is marked with its status.

## Sources

- Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents). Secondary summaries say the planner writes a feature list, a progress file, and an init script, and that agents may change only the status fields. Check the original text.
- GitHub, [Spec Kit](https://github.github.com/spec-kit/) and [Spec-driven development with AI](https://github.blog/ai-and-ml/generative-ai/spec-driven-development-with-ai-get-started-with-a-new-open-source-toolkit/). The workflow is specify, plan, tasks, implement, and then check the code against the spec.
- EARS, Mavin et al. (2009): one testable requirement per sentence, with a fixed keyword form. Not checked online in this release.
- IEEE 29148 (requirements engineering): requirements must be necessary, unambiguous, complete, singular, feasible, verifiable, consistent, and traceable. Not checked online in this release.
- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html): small changes are reviewed faster and cause fewer defects. Secondary copies give about 200 lines as the guideline. Check the official page.

## Principles

1. **Start from the outcome.** The Overview states the user, the problem, and the result that counts as success. Write it in two or three sentences.
2. **Read the code before you write the design.** Record each relevant finding as `path:line` in Current state. Do not design against memory. This follows the harness pattern: the agent starts from the real state of the repository.
3. **Decide before you design.** List every big choice in Decisions before you write the Technology and Interfaces sections. Each open decision has its question, its options, and its trade-offs. Do not use an open decision as an answer.
4. **Make every requirement testable.** Write each requirement in EARS with a number, a unit, and a source. Replace adjectives such as "fast" or "secure" with numbers or named checks.
5. **Give each requirement an ID and a test.** Each acceptance criterion names the requirements it proves. Each test case names the requirement it tests. A requirement with no test is not finished.
6. **Cover the failure paths.** Each interface lists every error with its status, code, and message. Each external dependency lists its timeout, retry, and failure behavior.
7. **Write security and testing into the plan.** Section 6.8 is the threat model. Section 6.9 is the test strategy. Both are required, even when the answer is "None: reason".
8. **Slice vertically.** Each task changes the system in a way the user can run and test. Avoid tasks that only prepare files for later tasks.
9. **Keep tasks small.** A task changes one behavior and one area of files. Split a task when its **Files** list spans unrelated areas or when it would need more than one review pass. Google's small-change practice applies here.
10. **Make the dependency graph explicit.** Each task lists its **Depends on** IDs. Tasks with no dependency between them must not share a file. The file list is the contract that the guard hook and the scope check enforce.
11. **Plan milestones the user can check.** A milestone has a goal and a "done when" that a person can observe. A milestone ends with a runnable state.
12. **Record every assumption.** An implementation detail that the spec leaves open goes in **Assumptions** with its reason. A behavior that the spec leaves open is a decision, not an assumption.

## Procedure

1. Read `.specx/RULES.md`, `.specx/spec.md`, and every parent spec down to the target folder.
2. Name the target folder with the App Router rule: one feature, one folder, one `spec.md`.
3. Read the code the phase touches. Write each finding in Current state.
4. List the big choices. Group them in rounds of up to four. Ask the user and wait for each answer.
5. Collect the small choices on one defaults sheet. Wait for the reply.
6. Write Overview, Requirements, Acceptance criteria, and Design from the template in `.specx/_templates/spec.md`.
7. Write Security (6.8), Testing strategy (6.9), and Quality gates (6.10). Ask for each gate that the user has not decided.
8. Write Milestones and Tasks. Give each task its **Covers**, **Files**, **Depends on**, **Verification**, and **Steps**.
9. Write the tasks into `.specx/tasks.json` with status `draft`. Run `specx.py validate` and `specx.py render`.
10. Update `.specx/STATUS.md` with the new spec and its open decisions.
11. Show the spec to the user, with its open decisions. Keep the status `draft` until the user approves this version.

## Quality checklist

- Every requirement has an ID, one SHALL, a number, and a source.
- Every acceptance criterion names its requirements and its test levels.
- Every task has files, a verification command, and a dependency list.
- No two tasks without a dependency share a file.
- The dependency graph has no cycle (`specx.py validate`).
- Every error has a status, code, and message.
- Section 6.8 names the threat model and the ASVS level, or records the open decision.
- Section 6.9 names every test level and command, or records the open decision.
- Section 6.10 lists each binding gate, or says None and asks the user.
- No open decision is answered by the agent.
