"""Tests for specx.py and for the skill files. Run: python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'"""
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import specx  # noqa: E402

SKILLS = ("specx", "init", "plan", "execute", "review", "board", "quick")


def read_text(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def read_tasks(root):
    return json.loads(read_text(os.path.join(root, ".specx", "tasks.json")))["tasks"]


def run(root, *args):
    """Run specx.main with --root; return (exit code, stdout, stderr)."""
    out, err = io.StringIO(), io.StringIO()
    with redirect_stdout(out), redirect_stderr(err):
        code = specx.main(["--root", root] + list(args))
    return code, out.getvalue(), err.getvalue()


def write_settings(root, commit=True):
    d = os.path.join(root, ".specx")
    os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, "settings.json"), "w", encoding="utf-8") as f:
        json.dump({"question_level": "balanced", "commit": commit,
                   "models": {"planner": "m-a", "executor": "m-b", "verifier": "m-c"}}, f)


def make_project(tasks, spec_text="# ROOT\n\n" + " ".join(f"AUTH-T{i}" for i in range(1, 10)) + "\n"):
    root = tempfile.mkdtemp(prefix="specx-test-")
    d = os.path.join(root, ".specx")
    os.makedirs(os.path.join(d, "auth"))
    with open(os.path.join(d, "spec.md"), "w", encoding="utf-8") as f:
        f.write(spec_text)
    with open(os.path.join(d, "auth", "spec.md"), "w", encoding="utf-8") as f:
        f.write(spec_text)
    with open(os.path.join(d, "tasks.json"), "w", encoding="utf-8") as f:
        json.dump({"version": 1, "tasks": tasks}, f)
    return root


def task(tid, status="todo", deps=(), files=("src/a.py",), spec="auth/spec.md"):
    return {"id": tid, "title": tid, "type": "feature", "spec": spec, "milestone": None,
            "status": status, "depends_on": list(deps), "files": list(files), "agent": None,
            "branch": None, "pr": None, "updated": None, "log": []}


class CliTest(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(prefix="specx-root-")

    def tearDown(self):
        shutil.rmtree(self.root, ignore_errors=True)

    def test_settings_missing_fails_with_message(self):
        code, _, err = run(self.root, "settings")
        self.assertEqual(code, 1)
        self.assertIn("SpecX settings not found", err)

    def test_settings_prints_values_and_rejects_bad_commit(self):
        write_settings(self.root)
        code, out, _ = run(self.root, "settings")
        self.assertEqual(code, 0)
        self.assertIn("question_level=balanced", out)
        self.assertIn("commit=true", out)
        self.assertIn("executor=m-b", out)
        write_settings(self.root, commit="yes")
        code, _, err = run(self.root, "settings")
        self.assertEqual(code, 1)
        self.assertIn("commit must be true or false.", err)

    def test_scaffold_creates_layout_and_never_overwrites(self):
        code, out, _ = run(self.root, "scaffold")
        self.assertEqual(code, 0)
        for rel in ("RULES.md", "spec.md", "tasks.json", "STATUS.md",
                    os.path.join("_templates", "spec.md"), os.path.join("_templates", "tasks.md"),
                    os.path.join("_reviews", "README.md")):
            self.assertTrue(os.path.isfile(os.path.join(self.root, ".specx", rel)), rel)
        marker = os.path.join(self.root, ".specx", "STATUS.md")
        with open(marker, "w", encoding="utf-8") as f:
            f.write("mine")
        run(self.root, "scaffold")
        with open(marker, encoding="utf-8") as f:
            self.assertEqual(f.read(), "mine")

    def test_gitignore_block_follows_commit_choice_and_is_idempotent(self):
        run(self.root, "gitignore", "--commit", "yes")
        run(self.root, "gitignore", "--commit", "yes")
        text = read_text(os.path.join(self.root, ".gitignore"))
        self.assertEqual(text.count(specx.GATE_BEGIN), 1)
        self.assertIn(".specx/worktrees/", text)
        self.assertNotIn("\n.specx/\n", text)
        run(self.root, "gitignore", "--commit", "no")
        text = read_text(os.path.join(self.root, ".gitignore"))
        self.assertEqual(text.count(specx.GATE_BEGIN), 1)
        self.assertIn("\n.specx/\n", text)
        self.assertNotIn("worktrees", text)

    def test_gitignore_refuses_bare_specx_line_when_committing(self):
        with open(os.path.join(self.root, ".gitignore"), "w", encoding="utf-8") as f:
            f.write(".specx/\n")
        code, _, err = run(self.root, "gitignore", "--commit", "yes")
        self.assertEqual(code, 1)
        self.assertIn("Remove the line `.specx/`", err)

    def test_validate_accepts_a_valid_graph(self):
        root = make_project([task("AUTH-T1", "done", files=[]), task("AUTH-T2", "todo", ["AUTH-T1"])])
        code, out, _ = run(root, "validate")
        self.assertEqual(code, 0, out)

    def test_validate_reports_cycle_missing_dependency_and_unknown_status(self):
        root = make_project([task("AUTH-T1", "todo", ["AUTH-T2"]), task("AUTH-T2", "todo", ["AUTH-T1"]),
                             task("AUTH-T3", "todo", ["AUTH-T9"]), task("AUTH-T4", "nope")])
        code, _, err = run(root, "validate")
        self.assertEqual(code, 1)
        self.assertIn("dependency cycle", err)
        self.assertIn("AUTH-T9, which is not in tasks.json", err)
        self.assertIn("unknown status", err)

    def test_validate_requires_files_and_spec_mention(self):
        root = make_project([task("AUTH-T1", "todo", files=[]), task("AUTH-T99", "todo", spec="auth/spec.md")])
        code, _, err = run(root, "validate")
        self.assertEqual(code, 1)
        self.assertIn("AUTH-T1 needs a non-empty files list before it can be built.", err)
        self.assertIn("AUTH-T99 is not mentioned in auth/spec.md", err)

    def test_wave_skips_unmet_dependencies_and_overlapping_files(self):
        root = make_project([
            task("AUTH-T1", "done", files=[]),
            task("AUTH-T2", "todo", ["AUTH-T1"], files=["a.py"]),
            task("AUTH-T3", "todo", ["AUTH-T1"], files=["a.py"]),
            task("AUTH-T4", "todo", ["AUTH-T2"], files=["c.py"]),
            task("AUTH-T5", "todo", [], files=["d.py"]),
        ])
        code, out, _ = run(root, "wave")
        self.assertEqual(code, 0)
        data = json.loads(out)
        self.assertEqual(data["ready"], ["AUTH-T2", "AUTH-T5"])
        self.assertEqual(data["waiting"], ["AUTH-T3", "AUTH-T4"])

    def test_task_set_updates_and_logs_the_task(self):
        root = make_project([task("AUTH-T1", "todo")])
        code, out, err = run(root, "task", "set", "AUTH-T1", "--status", "in-progress", "--agent", "exec-1",
                             "--branch", "specx/AUTH-T1", "--note", "started")
        self.assertEqual(code, 0, err)
        saved = read_tasks(root)[0]
        self.assertEqual(saved["status"], "in-progress")
        self.assertEqual(saved["agent"], "exec-1")
        self.assertEqual(saved["log"][-1]["text"], "started")
        self.assertTrue(saved["updated"].endswith("Z"))

    def test_task_set_rejects_bad_status_and_unknown_task(self):
        root = make_project([task("AUTH-T1", "todo")])
        code, _, err = run(root, "task", "set", "AUTH-T1", "--status", "merged")
        self.assertEqual(code, 1)
        self.assertIn("status must be one of", err)
        code, _, err = run(root, "task", "set", "AUTH-T7", "--status", "done")
        self.assertEqual(code, 1)
        self.assertIn("AUTH-T7 is not in tasks.json", err)

    def test_task_set_refuses_a_change_that_breaks_validation(self):
        root = make_project([task("AUTH-T1", "todo"), task("AUTH-T2", "draft", ["AUTH-T1"])])
        code, _, err = run(root, "task", "set", "AUTH-T1", "--status", "bogus-but-valid-check")
        self.assertEqual(code, 1)
        before = read_tasks(root)[0]
        self.assertEqual(before["status"], "todo")

    def test_validate_reports_priority_rank_and_duplicate_defects(self):
        # BOARD-AC11: one unknown priority, one invalid rank, one duplicate rank.
        bad_priority = dict(task("AUTH-T1"), priority="critical")
        bad_rank = dict(task("AUTH-T2"), rank=0)
        root = make_project([bad_priority, bad_rank, dict(task("AUTH-T3"), rank=1),
                             dict(task("AUTH-T4"), rank=1)])
        code, _, err = run(root, "validate")
        self.assertEqual(code, 1)
        self.assertEqual(err.splitlines(), [
            "AUTH-T1 has an unknown priority.",
            "AUTH-T2 has an invalid rank.",
            "AUTH-T3 and AUTH-T4 have the same rank in todo/medium.",
        ])

    def test_unranked_tasks_are_not_duplicates(self):
        root = make_project([task("AUTH-T1"), task("AUTH-T2")])
        code, out, err = run(root, "validate")
        self.assertEqual(code, 0, err)

    def test_missing_priority_counts_as_medium_for_duplicates(self):
        root = make_project([dict(task("AUTH-T1"), rank=1), dict(task("AUTH-T2"), priority="medium", rank=1)])
        code, _, err = run(root, "validate")
        self.assertEqual(code, 1)
        self.assertEqual(err.splitlines(), ["AUTH-T1 and AUTH-T2 have the same rank in todo/medium."])

    def test_unhashable_status_or_priority_is_reported_not_crashed(self):
        root = make_project([dict(task("AUTH-T1"), rank=1, status=["todo"]),
                             dict(task("AUTH-T2"), rank=1, priority=["high"])])
        code, _, err = run(root, "validate")
        self.assertEqual(code, 1)
        self.assertIn("AUTH-T1 has an unknown status.", err)
        self.assertIn("AUTH-T2 has an unknown priority.", err)

    def test_task_set_stores_priority_and_rank(self):
        root = make_project([task("AUTH-T1")])
        code, _, err = run(root, "task", "set", "AUTH-T1", "--priority", "high", "--rank", "2")
        self.assertEqual(code, 0, err)
        saved = read_tasks(root)[0]
        self.assertEqual(saved["priority"], "high")
        self.assertEqual(saved["rank"], 2)

    def test_task_set_rejects_bad_priority_and_rank(self):
        root = make_project([task("AUTH-T1")])
        code, _, err = run(root, "task", "set", "AUTH-T1", "--priority", "critical")
        self.assertEqual(code, 1)
        self.assertIn("priority must be one of: urgent, high, medium, low.", err)
        for bad in ("0", "-1", "1.5", "x", ""):
            code, _, err = run(root, "task", "set", "AUTH-T1", "--rank", bad)
            self.assertEqual(code, 1, bad)
            self.assertIn("rank must be a whole number from 1.", err)
        self.assertNotIn("rank", read_tasks(root)[0])

    def test_task_set_refuses_a_duplicate_rank(self):
        root = make_project([dict(task("AUTH-T1"), rank=1), task("AUTH-T2")])
        code, _, err = run(root, "task", "set", "AUTH-T2", "--rank", "1")
        self.assertEqual(code, 1)
        self.assertEqual(err.splitlines(), ["AUTH-T1 and AUTH-T2 have the same rank in todo/medium."])
        self.assertNotIn("rank", read_tasks(root)[1])

    def test_render_command_is_gone(self):
        root = make_project([task("AUTH-T1", "done", files=[])])
        with self.assertRaises(SystemExit):
            run(root, "render")
        self.assertFalse(os.path.exists(os.path.join(root, ".specx", "board")))


class BoardPageTest(unittest.TestCase):
    # The board is one HTML file. It has no server and makes no network requests.
    PAGE = os.path.join(PLUGIN, "board", "board.html")

    def page(self):
        with open(self.PAGE, encoding="utf-8") as f:
            return f.read()

    def test_page_reads_and_writes_tasks_json_through_the_folder_handle(self):
        html = self.page()
        self.assertIn("<title>SpecX board</title>", html)
        self.assertIn("showDirectoryPicker", html)
        self.assertIn('getFileHandle("tasks.json")', html)
        self.assertIn("createWritable", html)
        self.assertIn("REFRESH_MS = 2000", html)

    def test_page_makes_no_network_requests(self):
        html = self.page()
        for token in ("fetch(", "XMLHttpRequest", "WebSocket", "EventSource", "<script src", "<link "):
            self.assertNotIn(token, html)

    def test_page_keeps_the_board_rules(self):
        html = self.page()
        self.assertIn("Only a draft task with an approved spec can move to To do.", html)
        self.assertIn("Done and cancelled tasks do not move.", html)


class SkillTest(unittest.TestCase):
    def read(self, rel):
        with open(os.path.join(PLUGIN, rel), encoding="utf-8") as f:
            return f.read()

    def test_each_skill_has_frontmatter_matching_its_folder(self):
        for name in SKILLS:
            text = self.read(f"skills/{name}/SKILL.md")
            self.assertTrue(text.startswith("---\n"), name)
            self.assertIn(f"\nname: {name}\n", text, name)
            self.assertRegex(text, r"\ndescription: .+\n", name)

    def test_no_commands_folder_and_no_old_layout_paths(self):
        self.assertFalse(os.path.exists(os.path.join(PLUGIN, "commands")))
        for name in SKILLS:
            text = self.read(f"skills/{name}/SKILL.md")
            self.assertNotIn("specx/TASKS.md", text, name)
            self.assertNotIn("../specx-", text, name)
            self.assertNotIn("plugins/specx/", text, name)

    def test_skills_call_the_script_through_the_plugin_root(self):
        for name in ("init", "plan", "execute", "review"):
            text = self.read(f"skills/{name}/SKILL.md")
            self.assertIn('"${CLAUDE_PLUGIN_ROOT}/scripts/specx.py"', text, name)

    def test_method_sources_are_in_each_skill_file(self):
        sources = {
            "plan": "https://www.anthropic.com/engineering/",
            "execute": "https://genai.owasp.org/",
            "review": "https://playwright.dev/docs/best-practices",
        }
        for name, source in sources.items():
            self.assertIn(source, self.read(f"skills/{name}/SKILL.md"), name)
        self.assertIn("ASVS", self.read("skills/review/SKILL.md"))
        self.assertIn("MIT License", self.read("skills/execute/SKILL.md"))

    def test_no_skill_points_to_a_reference_file(self):
        for name in SKILLS:
            text = self.read(f"skills/{name}/SKILL.md")
            self.assertNotIn("references/", text, name)
            self.assertFalse(os.path.exists(os.path.join(PLUGIN, "skills", name, "references")), name)

    def test_procedural_sentences_are_short(self):
        for name in SKILLS:
            steps = self.read(f"skills/{name}/SKILL.md").split("\n---\n")[0]
            for line in steps.splitlines():
                if re.match(r"^\s*(\d+\.|-)\s", line) and "```" not in line:
                    text = re.sub(r"`[^`]*`", "", re.sub(r"^\s*(\d+\.|-)\s+", "", line))
                    self.assertLessEqual(len(text.split()), 40, f"{name}: {line}")

    def test_rules_match_the_layout_and_keep_the_user_decisions(self):
        rules = self.read("rules/RULES.md")
        self.assertIn("## Layout", rules)
        self.assertIn(".specx/tasks.json", rules)
        self.assertNotIn("TASKS.md", rules)
        self.assertIn("Decision (user, 2026-12-03)", rules)
        self.assertIn("Execute opens pull requests but never merges them.", rules)

class StandardsTest(unittest.TestCase):
    PLAN = "skills/plan/SKILL.md"
    EXECUTE = "skills/execute/SKILL.md"
    REVIEW = "skills/review/SKILL.md"

    def read(self, rel):
        with open(os.path.join(PLUGIN, rel), encoding="utf-8") as f:
            return f.read()

    def test_each_method_has_sources_and_a_status_for_each(self):
        for rel in (self.PLAN, self.EXECUTE, self.REVIEW):
            text = self.read(rel)
            self.assertIn("### Sources", text, rel)
            self.assertTrue("Confirmed" in text or "Not checked" in text or "NOT confirmed" in text, rel)

    def test_each_method_names_the_rules_it_enforces(self):
        self.assertIn("### 4. Write requirements that a test can prove", self.read(self.PLAN))
        self.assertIn("## Part B. The orchestrator", self.read(self.EXECUTE))
        self.assertIn("### A3. Choose the test method", self.read(self.EXECUTE))
        self.assertIn("### 2.4 Tests", self.read(self.REVIEW))
        self.assertIn("#### 4.2 Choose locators in this order", self.read(self.REVIEW))
        self.assertIn("### A01 Broken Access Control", self.read(self.REVIEW))

    def test_llm_numbering_is_the_2026_edition(self):
        for rel in (self.REVIEW, self.EXECUTE):
            self.assertNotIn("LLM06:2026", self.read(rel), rel)
        self.assertIn("LLM03:2026 Excessive Agency", self.read(self.REVIEW))
        self.assertNotIn("LLM06:2025 Excessive", self.read(self.EXECUTE))

    def test_unconfirmed_standards_are_not_quoted_as_fact(self):
        text = self.read(self.REVIEW)
        self.assertIn("NOT confirmed in this release", text)
        self.assertIn("Cite a practice only by its group", text)


if __name__ == "__main__":
    unittest.main()
