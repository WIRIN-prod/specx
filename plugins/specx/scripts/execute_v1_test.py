import os
import re
import unittest

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(PLUGIN_DIR, "skills", "execute-v1", "SKILL.md")


def read_skill():
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


class ExecuteV1SkillTest(unittest.TestCase):
    def test_skill_has_eight_steps_in_order(self):
        text = read_skill()
        steps = re.findall(r"^(\d+)\. ", text, re.M)
        self.assertEqual(steps, [str(n) for n in range(1, 9)])

    def test_skill_names_settings_executor_and_coding_guide(self):
        text = read_skill()
        self.assertIn("load_settings", text)
        self.assertIn("models.executor", text)
        self.assertIn("guides/coding.md", text)

    def test_skill_does_not_merge(self):
        text = read_skill()
        self.assertNotIn("gh pr merge", text)
        self.assertNotIn("git merge", text)


if __name__ == "__main__":
    unittest.main()
