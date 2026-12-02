import os
import re
import unittest

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(PLUGIN_DIR, "skills", "verify-v1", "SKILL.md")


def read_skill():
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


class VerifyV1SkillTest(unittest.TestCase):
    def test_skill_has_seven_steps_in_order(self):
        text = read_skill()
        steps = re.findall(r"^(\d+)\. ", text, re.M)
        self.assertEqual(steps, [str(n) for n in range(1, 8)])

    def test_skill_names_settings_verifier_and_standalone_agent(self):
        text = read_skill()
        self.assertIn("load_settings", text)
        self.assertIn("models.verifier", text)
        self.assertIn("standalone", text)

    def test_skill_does_not_commit_or_merge(self):
        text = read_skill()
        self.assertNotIn("git commit", text)
        self.assertNotIn("git merge", text)
        self.assertNotIn("gh pr merge", text)


if __name__ == "__main__":
    unittest.main()
