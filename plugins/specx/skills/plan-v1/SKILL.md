---
name: plan-v1
description: Write one build-ready SpecX plan for one phase from the plan template, at the question level set in the project settings. Plan writes specs only, never application code.
---

# SpecX plan (v1)

Plan writes one spec for one phase. It writes no application code. Write all text in ASD-STE100.

## 1. Read the rules and the context

1. Read `specx/RULES.md`. Follow it for every step below.
2. Read `specx/spec.md`, then every parent `spec.md` down to the target folder.
3. Ask the user for the target spec path if it is not clear. Do not overwrite an existing `spec.md`.

## 2. Load the settings

1. Run this command from the project root:

   ```bash
   python3 -c "import sys; sys.path.insert(0, '${CLAUDE_PLUGIN_ROOT}/scripts'); import settings as s
try: print(s.load_settings('specx/settings.json'))
except s.SettingsError as e: print(e, file=sys.stderr); sys.exit(1)"
   ```

2. If the command exits with status 1, show its error text and stop.
3. Read `question_level` from the output. Its value is `minimal`, `balanced`, or `full`.

## 3. Ask questions at the set level

1. Ask the user only about the choices that the level sets:
   - `minimal`: product behavior, scope, and data storage.
   - `balanced`: product behavior, scope, architecture, data storage, and security.
   - `full`: every big choice in the rules.
2. Group the questions in rounds of up to four.
3. Decide every other choice yourself. Write each one in the Assumptions part with its reason.
4. Stop the work until the user answers each open question.

## 4. Write the plan

1. Copy `${CLAUDE_PLUGIN_ROOT}/templates/specx/PLAN_TEMPLATE.md` to the target `spec.md`.
2. Replace each `{{...}}` value in the front matter. Set `status` to `draft`.
3. Replace each placeholder line with the spec text. Keep the six parts in their order.
4. Write each rule as an EARS requirement. Use THE SYSTEM SHALL, WHEN, WHILE, WHERE, IF, or THEN.
5. Keep every sentence short. Use one instruction in each sentence.
