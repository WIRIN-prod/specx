import json
import os
import re
import subprocess
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(HERE, "..", "skills", "specx", "SKILL.md")

HEADINGS = [
    "Overview",
    "Install",
    "Settings",
    "Init",
    "Plan",
    "Execute",
    "Plan template",
    "Verify",
    "Coding guide",
]
PROCEDURAL_SECTIONS = {3, 4, 5, 6, 8}
PLUGIN_REFERENCES = [
    "plugins/",
    "${CLAUDE_PLUGIN_ROOT}",
    "skills/",
    "settings.py",
    "templates/",
    "guides/",
]


def read_skill():
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


def code_blocks(text):
    """Return (section, language, body) for each fenced block."""
    section, blocks, current = 0, [], None
    for line in text.splitlines():
        if current is not None:
            if line.startswith("```"):
                blocks.append(current)
                current = None
            else:
                current[2].append(line)
            continue
        m = re.match(r"^## (\d+)\. ", line)
        if m:
            section = int(m.group(1))
        if line.startswith("```"):
            current = [section, line[3:].strip(), []]
    return [(s, lang, "\n".join(body)) for s, lang, body in blocks]


def sentence_count(line):
    """Count sentences in a step line: a "." followed by a space or the line end."""
    text = re.sub(r"^\s*(\d+\.|-)\s+", "", line)
    text = re.sub(r"`[^`]*`", "", text).replace("`", "")
    return len(re.findall(r"\.(?=\s|$)", text))


def prose(text):
    """Return (section, line) for each line outside fenced blocks."""
    section, in_code, out = 0, False, []
    for line in text.splitlines():
        if line.startswith("```"):
            in_code = not in_code
            continue
        m = re.match(r"^## (\d+)\. ", line)
        if not in_code and m:
            section = int(m.group(1))
        if not in_code:
            out.append((section, line))
    return out


class SpecxSkillTest(unittest.TestCase):
    def test_skill_has_nine_sections_in_order(self):
        found = re.findall(r"^## (\d+)\. (.+)$", read_skill(), re.M)
        expected = [(str(i + 1), name) for i, name in enumerate(HEADINGS)]
        self.assertEqual(found, expected)

    def test_skill_has_no_plugin_paths_or_file_references(self):
        text = read_skill()
        for needle in PLUGIN_REFERENCES:
            self.assertNotIn(needle, text)
        self.assertNotRegex(text, r"\]\(")

    def test_settings_command_prints_values_or_fails_with_error_text(self):
        blocks = [body for s, lang, body in code_blocks(read_skill()) if s == 3 and lang == "bash"]
        self.assertEqual(len(blocks), 1)
        command = blocks[0]
        valid = {
            "question_level": "balanced",
            "models": {"planner": "model-a", "executor": "model-b", "verifier": "model-c"},
        }
        with tempfile.TemporaryDirectory() as tmp:
            os.makedirs(os.path.join(tmp, "specx"))
            path = os.path.join(tmp, "specx", "settings.json")

            run = subprocess.run(["bash", "-c", command], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(run.returncode, 1, "missing file must exit with status 1")
            self.assertEqual(
                run.stderr.strip(),
                "SpecX settings not found at specx/settings.json. Run SpecX init.",
            )

            with open(path, "w", encoding="utf-8") as f:
                json.dump(valid, f)
            run = subprocess.run(["bash", "-c", command], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(run.returncode, 0, run.stderr)
            self.assertIn("question_level=balanced", run.stdout)
            self.assertIn("planner=model-a", run.stdout)
            self.assertIn("executor=model-b", run.stdout)
            self.assertIn("verifier=model-c", run.stdout)

            with open(path, "w", encoding="utf-8") as f:
                json.dump(dict(valid, question_level="bogus"), f)
            run = subprocess.run(["bash", "-c", command], cwd=tmp, capture_output=True, text=True)
            self.assertEqual(run.returncode, 1)
            self.assertEqual(
                run.stderr.strip(),
                "question_level must be minimal, balanced, or full.",
            )

    def test_sentences_have_at_most_25_words_and_steps_have_no_and_or_then(self):
        for section, line in prose(read_skill()):
            stripped = re.sub(r"^(\d+\.|-)\s+", "", line.strip())
            for sentence in re.split(r"(?<=[.!?])\s+", stripped):
                self.assertLessEqual(len(sentence.split()), 25, sentence)
            if section in PROCEDURAL_SECTIONS and re.match(r"^\s*(\d+\.|-)\s", line):
                self.assertNotIn(" and ", f" {line} ", line)
                self.assertNotIn(" then ", f" {line} ", line)
                self.assertLessEqual(sentence_count(line), 1, line)
                if re.search(r"\bTHEN\b", line):
                    self.assertIn("THE SYSTEM SHALL", line, line)


if __name__ == "__main__":
    unittest.main()
