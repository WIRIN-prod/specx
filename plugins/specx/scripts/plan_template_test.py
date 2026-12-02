import os
import re
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = os.path.join(HERE, "..", "templates", "specx", "PLAN_TEMPLATE.md")
PARTS = ["Overview", "Technical design", "Behavior", "Checks", "Tasks", "Assumptions"]
KEYS = ["id", "title", "status", "version", "parent", "depends_on"]
MAX_WORDS = 25


def split_template():
    with open(TEMPLATE, encoding="utf-8") as f:
        lines = f.read().split("\n")
    if not lines or lines[0] != "---":
        raise AssertionError("template has no front matter")
    end = lines.index("---", 1)
    return lines[1:end], lines[end + 1:]


class PlanTemplateTest(unittest.TestCase):
    def test_parts_are_headings_in_order(self):
        _, body = split_template()
        headings = [re.sub(r"^#+\s*", "", line).strip() for line in body if line.startswith("#")]
        self.assertEqual(headings, PARTS)

    def test_front_matter_has_six_keys(self):
        front, _ = split_template()
        keys = [line.split(":", 1)[0] for line in front if ":" in line]
        self.assertEqual(keys, KEYS)

    def test_no_sentence_has_more_than_25_words(self):
        _, body = split_template()
        text = "\n".join(line for line in body if not line.startswith("#"))
        for sentence in re.split(r"[.!?]", text):
            self.assertLessEqual(len(sentence.split()), MAX_WORDS, sentence.strip())


if __name__ == "__main__":
    unittest.main()
