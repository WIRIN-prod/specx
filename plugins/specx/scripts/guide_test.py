import os
import unittest

PLUGIN_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GUIDE = os.path.join(PLUGIN_DIR, "guides", "coding.md")
NOTICE = os.path.join(PLUGIN_DIR, "NOTICE")


class GuideTest(unittest.TestCase):
    def test_guide_file_exists(self):
        self.assertTrue(os.path.isfile(GUIDE), f"missing {GUIDE}")

    def test_guide_has_smallest_change_heading(self):
        with open(GUIDE, encoding="utf-8") as f:
            self.assertIn("## The smallest complete change", f.read())

    def test_notice_has_copyright_and_license(self):
        with open(NOTICE, encoding="utf-8") as f:
            text = f.read()
        self.assertIn("Copyright (c) 2026 DietrichGebert", text)
        self.assertIn("MIT License", text)


if __name__ == "__main__":
    unittest.main()
