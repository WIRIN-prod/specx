---
name: init
description: Set the SpecX model for each role and the question level, and save them in specx/settings.json. Writes no other file.
---

# SpecX init

Init saves the project settings. It asks the user for one model for each role. It asks the user for the question level. It writes only `specx/settings.json`. Write all text in ASD-STE100.

## Steps

1. Check whether the file `specx/settings.json` exists.
   - If it exists, show its path to the user.
   - Ask the user whether to replace it.
   - Stop if the user does not choose replace.
2. Ask the user one question round with four questions.
   - Planner model: the model for `plan`.
   - Executor model: the model for `execute`.
   - Verifier model: the model for `verify`.
   - Question level: `minimal`, `balanced` (recommended), or `full`.
3. Check each model answer. Each answer must be a non-empty string.
   - If an answer is empty, ask the user again for that answer.
4. Write `specx/settings.json` with the answers. Use this shape:

   ```json
   {"question_level": <level>, "models": {"planner": <model>, "executor": <model>, "verifier": <model>}}
   ```

5. Run `load_settings` on the file. Run this command from the project root:

   ```bash
   python3 -B -c "import sys; sys.path.insert(0, '${CLAUDE_PLUGIN_ROOT}/scripts'); import settings as s
try: print(s.load_settings('specx/settings.json'))
except s.SettingsError as e: print(e, file=sys.stderr); sys.exit(1)"
   ```

   If the command exits with status 1, show its error text. Stop.
6. Show the saved settings to the user. Show the `question_level` value and each value in `models`.
