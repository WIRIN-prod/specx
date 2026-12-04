# Execution standards

This file tells the executor and the orchestrator how to build approved tasks. It combines the practices below.

## Sources

- Anthropic, [Effective harnesses for long-running agents](https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents). Secondary summaries say each session starts from the progress record and git history, works on one feature at a time, and leaves the code in a clean, committed state. Check the original text.
- OWASP, [LLM06:2025 Excessive Agency](https://genai.owasp.org/llmrisk/llm062025-excessive-agency/). Limit each agent's tools and permissions, keep a human in the loop for high-impact actions, and enforce authorization outside the model.
- Google, [Small CLs](https://google.github.io/eng-practices/review/developer/small-cls.html). Small changes, reviewed quickly.

## Principles

1. **Read the state first.** Each session reads `.specx/tasks.json`, the git log of the delivery branch, and the spec chain before it changes anything.
2. **Use one isolated workspace per task.** Each task runs in its own git worktree on its own branch. Parallel tasks never share a working tree.
3. **Let the tool pick the work.** `specx.py wave` returns the tasks that can run now. The orchestrator does not choose tasks from memory.
4. **Keep the scope narrow.** The executor changes only the files in **Files**. A scope file in the worktree's git directory lets the guard hook block other writes. The orchestrator checks the changed paths again after the run.
5. **Limit each agent's power.** The executor gets the task text, its files, and its verification commands. It does not get push, merge, or credential rights. A high-impact action needs the user's approval (OWASP LLM06).
6. **Stack dependent work.** A task with one dependency starts from that dependency's branch. Its pull request targets that branch. A task with two or more dependencies is blocked and reported.
7. **Check before you commit.** Run each verification command. Record its output and exit code. A failed check never produces a commit.
8. **Retry once, then stop that task.** A failed check or verdict gets one repair pass with the failure output. A second failure marks the task `blocked`. Other tasks continue.
9. **Record every change in tasks.json.** Each status change, agent name, branch, and pull request URL goes through `specx.py task set`. The board shows them at once.
10. **Open pull requests, never merge them.** Each task opens one pull request with a title that starts with the task ID. The user reviews and merges.
11. **Leave a clean state.** Before a task ends, the worktree has no uncommitted changes outside its files, and the checks pass or the task is `blocked`.
12. **Report gaps, do not fill them.** If the spec leaves a behavior open, mark the task `blocked` with the gap. Log implementation details as assumptions.

## Procedure

1. Run `specx.py settings`. Stop if it fails.
2. Read `.specx/RULES.md` and the spec chain of each approved spec.
3. Run `specx.py validate`. Stop on any problem and report it.
4. Run `specx.py wave`. Start the `ready` tasks. Mark each `ready` task `in-progress` with `task set --agent --branch`.
5. For each task, create the worktree from its base, write the scope file, and start one executor subagent.
6. Start all executors of a wave in one message so they run in parallel.
7. When an executor finishes, check its changed paths, run the verification commands, commit, and mark the task `in-review`.
8. Run the independent check (see the review skill). On FAIL, repair once. On a second FAIL, mark the task `blocked`.
9. Open the pull request with `gh pr create --base <base> --head specx/<id>`. Store the URL with `task set --pr`.
10. Run `specx.py wave` again. Repeat until no task is `todo`.
11. Run the milestone reviews. Write the final report and stop.

## Final report

The final report lists, in this order: pull requests awaiting approval, blocked tasks with reasons, assumptions, open decisions, and milestone review results. It names what was not checked.
