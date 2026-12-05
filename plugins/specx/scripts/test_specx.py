"""Tests for specx.py and for the skill files. Run: python3 -m unittest discover -s plugins/specx/scripts -p 'test_specx.py'"""
import hashlib
import http.client
import io
import json
import os
import re
import shutil
import socket
import subprocess
import sys
import tempfile
import threading
import unittest
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
PLUGIN = os.path.abspath(os.path.join(HERE, ".."))
sys.path.insert(0, HERE)
import specx  # noqa: E402

SKILLS = ("specx", "init", "plan", "execute", "review", "board")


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

    def test_task_set_updates_logs_and_renders_board(self):
        root = make_project([task("AUTH-T1", "todo")])
        code, out, err = run(root, "task", "set", "AUTH-T1", "--status", "in-progress", "--agent", "exec-1",
                             "--branch", "specx/AUTH-T1", "--note", "started")
        self.assertEqual(code, 0, err)
        saved = read_tasks(root)[0]
        self.assertEqual(saved["status"], "in-progress")
        self.assertEqual(saved["agent"], "exec-1")
        self.assertEqual(saved["log"][-1]["text"], "started")
        self.assertTrue(saved["updated"].endswith("Z"))
        data = json.loads(read_text(os.path.join(root, ".specx", "board", "tasks.json")))
        self.assertEqual(data["tasks"][0]["agent"], "exec-1")
        self.assertTrue(data["generatedAt"].endswith("Z"))
        self.assertTrue(os.path.isfile(os.path.join(root, ".specx", "board", "index.html")))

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

    def test_render_copies_the_board_page(self):
        root = make_project([task("AUTH-T1", "done", files=[])])
        code, out, _ = run(root, "render")
        self.assertEqual(code, 0)
        html = read_text(os.path.join(root, ".specx", "board", "index.html"))
        self.assertIn("SpecX board", html)
        self.assertNotIn("innerHTML", html)


def approve_spec(root, spec="auth/spec.md"):
    text = "---\nid: AUTH\nstatus: approved\n---\n\n" + " ".join(f"AUTH-T{i}" for i in range(1, 10)) + "\n"
    with open(os.path.join(root, ".specx", spec), "w", encoding="utf-8") as f:
        f.write(text)


class MoveTest(unittest.TestCase):
    def setUp(self):
        self.root = None

    def tearDown(self):
        if self.root:
            shutil.rmtree(self.root, ignore_errors=True)

    def project(self, tasks):
        self.root = make_project(tasks)
        return self.root

    def refusal(self, tid, **kwargs):
        with self.assertRaises(specx.SpecxError) as cm:
            specx.move_task(self.root, tid, **kwargs)
        return cm.exception

    def test_band_move_renumbers_the_target_and_source_bands(self):
        # BOARD-AC12: medium has ranks 1, 2, 3; a low card moves to medium at position 2.
        root = self.project([dict(task("AUTH-T1"), priority="medium", rank=1),
                             dict(task("AUTH-T2"), priority="medium", rank=2),
                             dict(task("AUTH-T3"), priority="medium", rank=3),
                             dict(task("AUTH-T4"), priority="low", rank=1),
                             dict(task("AUTH-T5"), priority="low", rank=2)])
        specx.move_task(root, "AUTH-T4", priority="medium", rank=2)
        by_id = {t["id"]: t for t in read_tasks(root)}
        self.assertEqual(by_id["AUTH-T4"]["priority"], "medium")
        self.assertEqual(by_id["AUTH-T4"]["rank"], 2)
        self.assertEqual(by_id["AUTH-T2"]["rank"], 3)
        self.assertEqual(by_id["AUTH-T1"]["rank"], 1)
        self.assertEqual(by_id["AUTH-T3"]["rank"], 4)
        self.assertEqual(by_id["AUTH-T5"]["rank"], 1)

    def test_band_move_keeps_status_and_logs_each_changed_field(self):
        root = self.project([dict(task("AUTH-T1", "in-progress"), priority="medium", rank=1)])
        saved = specx.move_task(root, "AUTH-T1", priority="high", rank=1)
        stored = read_tasks(root)[0]
        self.assertEqual(saved["status"], "in-progress")
        self.assertEqual(stored["status"], "in-progress")
        self.assertEqual(stored["priority"], "high")
        self.assertEqual(stored["rank"], 1)
        self.assertTrue(stored["updated"].endswith("Z"))
        self.assertEqual([e["text"] for e in stored["log"]], ["priority: medium -> high"])

    def test_band_move_accepts_the_position_after_the_last_card(self):
        root = self.project([dict(task("AUTH-T1"), rank=1), dict(task("AUTH-T2"), rank=2),
                             dict(task("AUTH-T3"))])
        specx.move_task(root, "AUTH-T3", priority="medium", rank=3)
        by_id = {t["id"]: t for t in read_tasks(root)}
        self.assertEqual([by_id[i]["rank"] for i in ("AUTH-T1", "AUTH-T2", "AUTH-T3")], [1, 2, 3])

    def test_rank_out_of_range_is_refused_and_changes_no_file(self):
        root = self.project([dict(task("AUTH-T1"), rank=1), dict(task("AUTH-T2"), rank=2)])
        before = read_text(os.path.join(root, ".specx", "tasks.json"))
        err = self.refusal("AUTH-T1", priority="medium", rank=4)
        self.assertEqual(str(err), "rank is out of range.")
        self.assertEqual((err.http_status, err.code), (400, "invalid_input"))
        err = self.refusal("AUTH-T1", priority="medium", rank=0)
        self.assertEqual(str(err), "rank must be a whole number from 1.")
        self.assertEqual(read_text(os.path.join(root, ".specx", "tasks.json")), before)

    def test_bad_priority_and_rank_types_are_refused(self):
        self.project([task("AUTH-T1")])
        self.assertEqual(str(self.refusal("AUTH-T1", priority="critical", rank=1)),
                         "priority must be one of: urgent, high, medium, low.")
        for bad in ("1", True, 1.5):
            self.assertEqual(str(self.refusal("AUTH-T1", priority="medium", rank=bad)),
                             "rank must be a whole number from 1.")

    def test_queue_move_sets_todo_for_a_draft_with_an_approved_spec(self):
        root = self.project([task("AUTH-T1", "draft")])
        approve_spec(root)
        saved = specx.move_task(root, "AUTH-T1", status="todo")
        self.assertEqual(saved["status"], "todo")
        stored = read_tasks(root)[0]
        self.assertEqual(stored["status"], "todo")
        self.assertEqual([e["text"] for e in stored["log"]], ["status: draft -> todo", "rank: none -> 1"])
        self.assertTrue(os.path.isfile(os.path.join(root, ".specx", "board", "tasks.json")))

    def test_queue_move_appends_to_the_todo_band_and_renumbers_drafts(self):
        root = self.project([dict(task("AUTH-T1", "todo"), rank=1),
                             dict(task("AUTH-T2", "draft"), rank=1),
                             dict(task("AUTH-T3", "draft"), rank=2, priority="high"),
                             dict(task("AUTH-T4", "draft"), rank=3)])
        approve_spec(root)
        specx.move_task(root, "AUTH-T2", status="todo")
        stored = {t["id"]: t for t in read_tasks(root)}
        self.assertEqual((stored["AUTH-T2"]["status"], stored["AUTH-T2"].get("priority", "medium"), stored["AUTH-T2"]["rank"]),
                         ("todo", "medium", 2))
        self.assertEqual(stored["AUTH-T4"]["rank"], 1)
        self.assertEqual(stored["AUTH-T3"]["rank"], 2)  # the high draft band is not renumbered

    def test_queue_move_is_refused_without_an_approved_spec(self):
        root = self.project([task("AUTH-T1", "draft")])
        before = read_text(os.path.join(root, ".specx", "tasks.json"))
        err = self.refusal("AUTH-T1", status="todo")
        self.assertEqual(str(err), "Only a draft task with an approved spec can move to To do.")
        self.assertEqual((err.http_status, err.code), (409, "move_refused"))
        self.assertEqual(read_text(os.path.join(root, ".specx", "tasks.json")), before)

    def test_queue_move_is_refused_for_a_task_that_is_not_draft(self):
        root = self.project([task("AUTH-T1", "blocked")])
        approve_spec(root)
        self.assertEqual(str(self.refusal("AUTH-T1", status="todo")),
                         "Only a draft task with an approved spec can move to To do.")

    def test_done_and_cancelled_tasks_do_not_move(self):
        root = self.project([dict(task("AUTH-T1", "done"), rank=1), task("AUTH-T2", "cancelled")])
        approve_spec(root)
        for tid, kwargs in (("AUTH-T1", {"priority": "high", "rank": 1}), ("AUTH-T1", {"status": "todo"}),
                            ("AUTH-T2", {"priority": "high", "rank": 1}), ("AUTH-T2", {"status": "todo"})):
            err = self.refusal(tid, **kwargs)
            self.assertEqual(str(err), "Done and cancelled tasks do not move.")
            self.assertEqual(err.http_status, 409)

    def test_other_status_changes_use_the_command_line(self):
        root = self.project([task("AUTH-T1", "draft")])
        approve_spec(root)
        for status in ("in-progress", "done", "draft", "nonsense"):
            self.assertEqual(str(self.refusal("AUTH-T1", status=status)),
                             "Status changes use the command line.")

    def test_body_must_be_one_of_the_two_forms(self):
        self.project([task("AUTH-T1")])
        message = "Send priority and rank, or status todo."
        for kwargs in ({}, {"priority": "high"}, {"rank": 1}, {"status": "todo", "rank": 1},
                       {"status": "todo", "priority": "high", "rank": 1}):
            err = self.refusal("AUTH-T1", **kwargs)
            self.assertEqual((str(err), err.http_status, err.code), (message, 400, "invalid_input"))

    def test_unknown_task_is_refused(self):
        self.project([task("AUTH-T1")])
        err = self.refusal("AUTH-T9", priority="high", rank=1)
        self.assertEqual((str(err), err.http_status, err.code),
                         ("Task AUTH-T9 is not in tasks.json.", 404, "unknown_task"))

    def test_move_with_no_change_writes_no_file_and_no_log(self):
        root = self.project([dict(task("AUTH-T1"), priority="high", rank=1)])
        before = read_text(os.path.join(root, ".specx", "tasks.json"))
        specx.move_task(root, "AUTH-T1", priority="high", rank=1)
        self.assertEqual(read_text(os.path.join(root, ".specx", "tasks.json")), before)
        self.assertEqual(read_tasks(root)[0]["log"], [])

    def test_result_that_breaks_validation_is_refused_and_changes_no_file(self):
        root = self.project([task("AUTH-T1", "draft", files=[])])
        approve_spec(root)
        before = read_text(os.path.join(root, ".specx", "tasks.json"))
        err = self.refusal("AUTH-T1", status="todo")
        self.assertEqual(str(err), "The move would make tasks.json invalid: "
                                   "AUTH-T1 needs a non-empty files list before it can be built.")
        self.assertEqual((err.http_status, err.code), (409, "move_refused"))
        self.assertEqual(read_text(os.path.join(root, ".specx", "tasks.json")), before)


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


class BoardServerTest(unittest.TestCase):
    """HTTP tests for specx.py board. They use port 8787, one server at a time."""

    def setUp(self):
        self.root = make_project([task("AUTH-T1", "todo"), task("AUTH-T2", "todo")])
        specx.render(self.root)
        self.server = specx.make_board_server(self.root)
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join()
        shutil.rmtree(self.root, ignore_errors=True)

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", specx.BOARD_PORT, timeout=5)
        sent = {"Origin": "http://localhost:8787", "Host": "localhost:8787"}
        sent.update(headers or {})
        conn.request(method, path, body=body, headers=sent)
        resp = conn.getresponse()
        data = resp.read()
        conn.close()
        return resp.status, dict(resp.getheaders()), data

    def move(self, payload, **headers):
        body = payload if isinstance(payload, bytes) else json.dumps(payload).encode()
        headers.setdefault("Content-Type", "application/json")
        return self.request("POST", "/api/tasks/AUTH-T1/move", body, headers)

    def file_hash(self):
        return hashlib.sha256(read_text(os.path.join(self.root, ".specx", "tasks.json")).encode()).hexdigest()

    def test_pages_send_the_three_security_headers(self):  # BOARD-R25, BOARD-R26
        status, headers, data = self.request("GET", "/")
        self.assertEqual(status, 200)
        self.assertIn(b"<title>SpecX board</title>", data)
        self.assertIn("default-src 'none'", headers["Content-Security-Policy"])
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")
        self.assertEqual(headers["Cross-Origin-Resource-Policy"], "same-origin")
        status, headers, data = self.request("GET", "/tasks.json")  # BOARD-AC10
        self.assertEqual(status, 200)
        self.assertEqual(headers["Content-Type"], "application/json; charset=utf-8")
        self.assertEqual(json.loads(data)["tasks"][0]["id"], "AUTH-T1")
        self.assertEqual(headers["X-Content-Type-Options"], "nosniff")

    def test_other_paths_return_not_found(self):  # BOARD-AC10
        for path in ("/tasks.js", "/../tasks.json", "/api/tasks/AUTH-T1"):
            status, _, data = self.request("GET", path)
            self.assertEqual(status, 404)
            self.assertEqual(json.loads(data)["error"]["code"], "not_found")

    def test_other_methods_return_405(self):
        status, _, data = self.request("PUT", "/api/tasks/AUTH-T1/move", b"{}", {"Content-Type": "application/json"})
        self.assertEqual(status, 405)
        self.assertEqual(json.loads(data)["error"]["message"], "Use GET or POST.")

    def test_foreign_origin_is_refused_and_no_file_changes(self):  # BOARD-AC6, BOARD-R21
        before = self.file_hash()
        status, _, data = self.move({"priority": "high", "rank": 1}, Origin="http://evil.example")
        self.assertEqual(status, 403)
        self.assertEqual(json.loads(data)["error"]["code"], "forbidden_origin")
        self.assertEqual(self.file_hash(), before)

    def test_post_without_origin_is_refused(self):  # BOARD-R21
        conn = http.client.HTTPConnection("127.0.0.1", specx.BOARD_PORT, timeout=5)
        conn.request("POST", "/api/tasks/AUTH-T1/move", body=b'{"priority":"high","rank":1}',
                     headers={"Host": "localhost:8787", "Content-Type": "application/json"})
        self.assertEqual(conn.getresponse().status, 403)
        conn.close()

    def test_other_host_is_refused(self):  # BOARD-R22
        status, _, _ = self.request("GET", "/", headers={"Host": "evil.example:8787"})
        self.assertEqual(status, 403)

    def test_body_limits_return_413_and_415(self):  # BOARD-AC7, BOARD-R23, BOARD-R24
        big = b'{"priority":"high","rank":1,"x":"' + b"a" * 4097 + b'"}'
        self.assertEqual(self.move(big)[0], 413)
        self.assertEqual(self.move(b"0123456789", **{"Content-Type": "text/plain"})[0], 415)

    def test_band_move_over_http_saves_and_returns_the_task(self):
        status, _, data = self.move({"priority": "high", "rank": 1})
        self.assertEqual(status, 200)
        self.assertEqual(json.loads(data)["task"]["priority"], "high")
        stored = {t["id"]: t for t in read_tasks(self.root)}
        self.assertEqual((stored["AUTH-T1"]["priority"], stored["AUTH-T1"]["rank"]), ("high", 1))

    def test_a_repeated_move_changes_nothing(self):  # BOARD-R27, section 6.4 idempotency
        self.move({"priority": "high", "rank": 1})
        before = self.file_hash()
        self.assertEqual(self.move({"priority": "high", "rank": 1})[0], 200)
        self.assertEqual(self.file_hash(), before)

    def test_queue_move_over_http_logs_the_board_marker(self):  # BOARD-AC2
        root = make_project([task("AUTH-T1", "draft")])
        approve_spec(root)
        self.server.specx_root = root
        status, _, _ = self.request("POST", "/api/tasks/AUTH-T1/move", b'{"status":"todo"}',
                                    {"Content-Type": "application/json"})
        self.assertEqual(status, 200)
        stored = read_tasks(root)[0]
        self.assertEqual(stored["status"], "todo")
        self.assertIn("status: draft -> todo (board)", [e["text"] for e in stored["log"]])
        shutil.rmtree(root, ignore_errors=True)

    def test_refused_and_malformed_moves_return_their_codes(self):  # BOARD-R28, section 6.3
        cases = [
            (b"not json", 400, "invalid_input", "The request is not valid JSON."),
            (b'{"priority":"high"}', 400, "invalid_input", "Send priority and rank, or status todo."),
            (b'{"status":"in-progress"}', 409, "move_refused", "Status changes use the command line."),
        ]
        for body, status_code, code, message in cases:
            status, _, data = self.move(body)
            self.assertEqual(status, status_code)
            self.assertEqual(json.loads(data)["error"], {"code": code, "message": message})
        status, _, data = self.request("POST", "/api/tasks/AUTH-T9/move", b'{"status":"todo"}',
                                       {"Content-Type": "application/json"})
        self.assertEqual((status, json.loads(data)["error"]["code"]), (404, "unknown_task"))


class BoardPortTest(unittest.TestCase):
    def test_a_busy_port_exits_with_status_one(self):  # BOARD-AC8, BOARD-R20
        root = make_project([task("AUTH-T1")])
        blocker = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        blocker.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        blocker.bind(("127.0.0.1", specx.BOARD_PORT))
        blocker.listen(1)
        try:
            code, _, err = run(root, "board")
        finally:
            blocker.close()
            shutil.rmtree(root, ignore_errors=True)
        self.assertEqual(code, 1)
        self.assertIn("Port 8787 is in use. Stop the other process and run again.", err)
