import os
import re
import unittest

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILL = os.path.join(PLUGIN_DIR, "skills", "init", "SKILL.md")


def read_skill():
    with open(SKILL, encoding="utf-8") as f:
        return f.read()


class InitSkillTest(unittest.TestCase):
    def test_skill_has_six_steps_in_order(self):
        text = read_skill()
        steps = re.findall(r"^(\d+)\. ", text, re.M)
        self.assertEqual(steps, [str(n) for n in range(1, 7)])

    def test_skill_names_settings_models_level_and_default(self):
        text = read_skill()
        self.assertIn("load_settings", text)
        self.assertIn("models", text)
        self.assertIn("question_level", text)
        self.assertIn("balanced", text)

    def test_skill_names_replace_and_settings_path(self):
        text = read_skill()
        self.assertIn("replace", text)
        self.assertIn("specx/settings.json", text)


if __name__ == "__main__":
    unittest.main()
