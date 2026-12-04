---
name: init
description: Set up SpecX in this project. Creates the .specx folder, asks for the models, the question level, and whether git tracks .specx, then writes the board. Use for /specx:init.
---

# SpecX init

Init creates the `.specx` folder and saves the project choices. It writes no spec and no code.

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
9. Run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/specx.py" --root . validate`, then `render`.
10. Show the saved settings. Show the board path `.specx/board/index.html`. Tell the user to open it in a browser.

## Rules for init

- Init writes only `.specx/settings.json`, the managed `.gitignore` block, and the generated board. It edits no other file.
- Init never answers a planning decision for the user.
