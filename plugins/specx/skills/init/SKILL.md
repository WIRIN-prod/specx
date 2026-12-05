---
name: init
description: Set up SpecX in this project. Creates the .specx folder, asks for the models, the question level, whether git tracks .specx, and the phase roadmap, then shows how to open the board. Use for /specx:init.
---

# SpecX init

Init sets up the project. It creates the `.specx` folder, saves the project choices, and records the phase roadmap. It writes no feature spec and no code.

## Steps

1. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . scaffold`.
   - Show the list of created files.
2. Check whether `.specx/settings.json` exists.
   - If it exists, show its path. Ask the user whether to replace it. Stop if the answer is no.
3. Ask the user the first round of questions.
   - Planner model: the model for `/specx:plan`.
   - Executor model: the model for `/specx:execute`.
   - Verifier model: the model for `/specx:review`.
   - Question level: `minimal`, `balanced` (recommended), or `full`. The level does not remove a big choice.
4. Ask the user the second round of questions.
   - Commit: yes (git tracks `.specx`, recommended) or no (git ignores all of `.specx`).
5. Check each answer. Each model must be a non-empty string. Ask again for an empty answer.
6. Write `.specx/settings.json` in this shape:

   ```json
   {"question_level": "<level>", "commit": true, "models": {"planner": "<model>", "executor": "<model>", "verifier": "<model>"}}
   ```

7. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . settings`.
   - If it exits with status 1, show the error. Stop.
8. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . gitignore --commit <yes|no>`.
   - If it exits with status 1, show the error. Stop. The error names the line to remove.
9. Ask the user for the phases, in one round.
   - For each phase, ask for: an ID (for example `P1`), a name, a goal in one sentence, and its milestones.
   - For each milestone, ask for a name and a check that the user can run to see it working.
   - Ask in order: the phases first, then the milestones of each phase.
   - Stop until the user answers. Do not invent a phase.
10. Write the phases into the **Milestones** section of `.specx/spec.md` as a table: Phase, Name, Goal, Milestone, Check, Status. Set every status to `draft`.
11. Show the table. Ask the user to approve it, or to change it. Nothing in the roadmap is approved until the user replies.
    - On approval, set each phase status to `approved`. Bump the version of `.specx/spec.md`. Add a row to its change log with the date and the user's words.
12. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`.
13. Update `.specx/STATUS.md` with the roadmap and whether it is approved.
14. Show the saved settings and the roadmap status. Show the board page `.specx/board/board.html`, created by the scaffold. Tell the user to open it in Chrome or Edge on the machine that holds the `.specx` folder, and choose the `.specx` folder.

## Rules for init

- Init writes only `.specx/settings.json`, `.specx/board/board.html` (a copy made by the scaffold), the managed `.gitignore` block, the phase table in `.specx/spec.md`, and `.specx/STATUS.md`. It edits no other file.
- Init never answers a planning decision for the user.
- Init never sets a phase to `approved` without the user's approval of that roadmap.
- Init never writes a feature spec. Plan writes the spec for one phase.
