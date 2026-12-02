import json
import os
import re
import unittest

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SKILLS_DIR = os.path.join(PLUGIN_DIR, "skills")
# plan and execute are reused by the renamed skills, so only these two stay removed.
OLD_SKILLS = ["explore", "review"]
NEW_SKILLS = ["plan", "execute", "verify"]
MANIFEST = os.path.join(PLUGIN_DIR, ".claude-plugin", "plugin.json")


class ReleaseTest(unittest.TestCase):
    def test_old_skill_directories_are_removed(self):
        for name in OLD_SKILLS:
            path = os.path.join(SKILLS_DIR, name)
            self.assertFalse(os.path.exists(path), f"{path} still exists")

    def test_new_skill_names_match_their_directories(self):
        for name in NEW_SKILLS:
            path = os.path.join(SKILLS_DIR, name, "SKILL.md")
            self.assertTrue(os.path.isfile(path), f"{path} is missing")
            with open(path, encoding="utf-8") as f:
                text = f.read()
            match = re.search(r"^name: (.+)$", text, re.M)
            self.assertIsNotNone(match, f"{path} has no name line")
            self.assertEqual(match.group(1).strip(), name)

    def test_plugin_version_is_one_point_zero(self):
        with open(MANIFEST, encoding="utf-8") as f:
            self.assertEqual(json.load(f)["version"], "1.0.0")


if __name__ == "__main__":
    unittest.main()
