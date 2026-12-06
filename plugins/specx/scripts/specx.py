#!/usr/bin/env python3
"""SpecX command line tool. Standard library only.

Commands:
  settings   check and print .specx/settings.json
  scaffold   create the .specx layout from the plugin, never overwrite a file
  gitignore  write the managed .gitignore block for the commit choice
  validate   check tasks.json against the specs and the dependency graph
  wave       print the tasks that can be built now, as JSON
  board      build .specx/board/board.html from tasks.json
"""
import argparse
import json
import os
import re
import shutil
import sys

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STATUSES = ("draft", "todo", "in-progress", "blocked", "in-review", "done", "cancelled")
PRIORITIES = ("urgent", "high", "medium", "low")
TYPES = ("feature", "bug", "chore", "spike")
ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9._-]*$")
GATE_BEGIN = "# >>> specx (managed by SpecX; do not edit this block)"
GATE_END = "# <<< specx (managed by SpecX)"
ROLES = ("planner", "executor", "verifier")
LEVELS = ("minimal", "balanced", "full")
class SpecxError(Exception):
    """A check failed. The message is shown to the user."""


def specx_dir(root):
    return os.path.join(os.path.abspath(root), ".specx")


def load_settings(root):
    path = os.path.join(specx_dir(root), "settings.json")
    if not os.path.isfile(path):
        raise SpecxError(f"SpecX settings not found at {path}. Run SpecX init.")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise SpecxError(f"SpecX settings are not valid JSON: {e}")
    if not isinstance(data, dict):
        raise SpecxError("SpecX settings must be a JSON object.")
    if data.get("question_level") not in LEVELS:
        raise SpecxError("question_level must be minimal, balanced, or full.")
    if not isinstance(data.get("commit"), bool):
        raise SpecxError("commit must be true or false.")
    models = data.get("models")
    if not isinstance(models, dict):
        raise SpecxError("models must be a JSON object.")
    for role in ROLES:
        if role not in models:
            raise SpecxError(f"models.{role} is required.")
        if not isinstance(models[role], str) or not models[role].strip():
            raise SpecxError(f"models.{role} must be a non-empty string.")
    return data


def cmd_settings(args):
    data = load_settings(args.root)
    print(f"question_level={data['question_level']}")
    print(f"commit={'true' if data['commit'] else 'false'}")
    for role in ROLES:
        print(f"{role}={data['models'][role]}")


def cmd_scaffold(args):
    base = specx_dir(args.root)
    sources = [
        (os.path.join(PLUGIN, "rules", "RULES.md"), os.path.join(base, "RULES.md")),
    ]
    layout = os.path.join(PLUGIN, "templates", "layout")
    for dirpath, _, names in os.walk(layout):
        for name in names:
            src = os.path.join(dirpath, name)
            rel = os.path.relpath(src, layout)
            sources.append((src, os.path.join(base, rel)))
    created = []
    for src, dst in sources:
        if os.path.exists(dst):
            continue
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        shutil.copyfile(src, dst)
        created.append(os.path.relpath(dst, os.path.abspath(args.root)))
    if not os.path.exists(board_path(args.root)):
        build_board(args.root)
        created.append(os.path.relpath(board_path(args.root), os.path.abspath(args.root)))
    print("created: " + (", ".join(created) if created else "nothing; all files exist"))


def cmd_gitignore(args):
    if args.commit not in ("yes", "no"):
        raise SpecxError("--commit must be yes or no.")
    path = os.path.join(os.path.abspath(args.root), ".gitignore")
    text = open(path, encoding="utf-8").read() if os.path.isfile(path) else ""
    lines = text.splitlines()
    if GATE_BEGIN in lines and GATE_END in lines:
        lines = lines[: lines.index(GATE_BEGIN)] + lines[lines.index(GATE_END) + 1 :]
    outside = [l.strip() for l in lines]
    if args.commit == "yes":
        if ".specx/" in outside or ".specx" in outside:
            raise SpecxError("Remove the line `.specx/` from .gitignore. It hides the record from git.")
        block = [GATE_BEGIN, ".specx/worktrees/", GATE_END]
    else:
        block = [GATE_BEGIN, ".specx/", GATE_END]
    while lines and lines[-1] == "":
        lines.pop()
    out = lines + ([""] if lines else []) + block
    with open(path, "w", encoding="utf-8") as f:
        f.write("\n".join(out) + "\n")
    print(f"managed block written to {path} (commit={args.commit})")


def read_tasks(root):
    path = os.path.join(specx_dir(root), "tasks.json")
    if not os.path.isfile(path):
        raise SpecxError(f"Task list not found at {path}. Run SpecX init.")
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
    except (json.JSONDecodeError, UnicodeDecodeError) as e:
        raise SpecxError(f"tasks.json is not valid JSON: {e}")
    if not isinstance(data, dict) or not isinstance(data.get("tasks"), list):
        raise SpecxError("tasks.json must be an object with a tasks list.")
    return data


def problems(root, data):
    """Return a list of problem strings; empty means valid."""
    return task_problems(root, data) + board_page_problems(root, data)


def task_problems(root, data):
    out, seen, tasks = [], set(), data["tasks"]
    base = specx_dir(root)
    by_id, ranked = {}, {}
    for i, t in enumerate(tasks):
        label = f"task #{i + 1}"
        if not isinstance(t, dict):
            out.append(f"{label} must be an object.")
            continue
        tid = t.get("id")
        if not isinstance(tid, str) or not ID_RE.match(tid):
            out.append(f"{label} has an invalid id.")
            continue
        label = tid
        if tid in seen:
            out.append(f"{label} is listed twice.")
        seen.add(tid)
        by_id[tid] = t
        if t.get("status") not in STATUSES:
            out.append(f"{label} has an unknown status.")
        if t.get("type") not in TYPES:
            out.append(f"{label} has an unknown type.")
        priority = t.get("priority", "medium")
        if priority not in PRIORITIES:
            out.append(f"{label} has an unknown priority.")
        rank = t.get("rank")
        if rank is not None and (type(rank) is not int or rank < 1):
            out.append(f"{label} has an invalid rank.")
        elif rank is not None and t.get("status") in STATUSES and priority in PRIORITIES:
            key =(t.get("status"), priority, rank)
            if key in ranked:
                out.append(f"{ranked[key]} and {label} have the same rank in {key[0]}/{priority}.")
            else:
                ranked[key] = label
        deps = t.get("depends_on", [])
        if not isinstance(deps, list) or not all(isinstance(d, str) for d in deps):
            out.append(f"{label} depends_on must be a list of ids.")
        files = t.get("files", [])
        if not isinstance(files, list):
            out.append(f"{label} files must be a list.")
            files = []
        if t.get("status") == "todo" and not files:
            out.append(f"{label} needs a non-empty files list before it can be built.")
        spec = t.get("spec")
        if not isinstance(spec, str) or not spec.endswith("spec.md"):
            out.append(f"{label} must name its spec file.")
        else:
            spec_path = os.path.join(base, spec)
            if not os.path.isfile(spec_path):
                out.append(f"{label}: spec file {spec} does not exist.")
            else:
                with open(spec_path, encoding="utf-8") as f:
                    if tid not in f.read():
                        out.append(f"{label} is not mentioned in {spec}.")
    for tid, t in by_id.items():
        for d in t.get("depends_on", []) if isinstance(t.get("depends_on", []), list) else []:
            if d not in by_id:
                out.append(f"{tid} depends on {d}, which is not in tasks.json.")
    out.extend(cycle_problems(by_id))
    return out


BOARD_DATA_OPEN = '<script id="board-data" type="application/json">'
BOARD_DATA_EMPTY = BOARD_DATA_OPEN + "null</script>"
BOARD_DATA_RE = re.compile(re.escape(BOARD_DATA_OPEN) + r"(.*?)</script>", re.S)


def board_path(root):
    return os.path.join(specx_dir(root), "board", "board.html")


def board_json(data):
    # Escape the characters that could end the script element or start markup.
    text = json.dumps(data, indent=2, ensure_ascii=False)
    return text.replace("<", "\\u003c").replace(">", "\\u003e").replace("&", "\\u0026")


def build_board(root):
    data = read_tasks(root)
    found = task_problems(root, data)
    if found:
        raise SpecxError("\n".join(found))
    with open(os.path.join(PLUGIN, "board", "board.html"), encoding="utf-8") as f:
        template = f.read()
    if template.count(BOARD_DATA_EMPTY) != 1:
        raise SpecxError("The board page template has no single data slot.")
    html = template.replace(BOARD_DATA_EMPTY, BOARD_DATA_OPEN + board_json(data) + "</script>")
    os.makedirs(os.path.dirname(board_path(root)), exist_ok=True)
    with open(board_path(root), "w", encoding="utf-8") as f:
        f.write(html)
    return board_path(root)


def board_page_problems(root, data):
    # The board page carries its own copy of tasks.json. A copy that differs is out of date.
    path = board_path(root)
    if not os.path.isfile(path):
        return []
    with open(path, encoding="utf-8") as f:
        match = BOARD_DATA_RE.search(f.read())
    try:
        same = match is not None and json.loads(match.group(1)) == data
    except ValueError:
        same = False
    return [] if same else ["board/board.html is out of date with tasks.json. Run specx.py board."]


def cycle_problems(by_id):
    state, out = {}, []

    def visit(node, stack):
        state[node] = 1
        for d in by_id[node].get("depends_on", []):
            if d not in by_id:
                continue
            if state.get(d) == 1:
                out.append("dependency cycle: " + " -> ".join(stack + [d]))
            elif state.get(d) is None:
                visit(d, stack + [d])
        state[node] = 2

    for node in by_id:
        if state.get(node) is None:
            visit(node, [node])
    return out


def cmd_board(args):
    path = build_board(args.root)
    print("board: " + os.path.relpath(path, os.path.abspath(args.root)))


def cmd_validate(args):
    data = read_tasks(args.root)
    found = problems(args.root, data)
    if found:
        raise SpecxError("\n".join(found))
    print(f"valid: {len(data['tasks'])} tasks")


def cmd_wave(args):
    data = read_tasks(args.root)
    found = problems(args.root, data)
    if found:
        raise SpecxError("\n".join(found))
    by_id = {t["id"]: t for t in data["tasks"]}
    ready, taken = [], set()
    for t in data["tasks"]:
        if t["status"] != "todo":
            continue
        if not all(by_id[d]["status"] in ("done", "in-review") for d in t.get("depends_on", [])):
            continue
        files = set(t.get("files", []))
        if any(p in taken for p in files):
            continue
        taken |= files
        ready.append(t["id"])
    waiting = [t["id"] for t in data["tasks"] if t["status"] == "todo" and t["id"] not in ready]
    print(json.dumps({"ready": ready, "waiting": waiting}, indent=2))


def build_parser():
    p = argparse.ArgumentParser(prog="specx.py", description="SpecX command line tool.")
    p.add_argument("--root", default=".", help="project root (default: current folder)")
    sub = p.add_subparsers(dest="command", required=True)
    sub.add_parser("settings").set_defaults(func=cmd_settings)
    sub.add_parser("scaffold").set_defaults(func=cmd_scaffold)
    g = sub.add_parser("gitignore")
    g.add_argument("--commit", required=True, choices=("yes", "no"))
    g.set_defaults(func=cmd_gitignore)
    sub.add_parser("validate").set_defaults(func=cmd_validate)
    sub.add_parser("wave").set_defaults(func=cmd_wave)
    sub.add_parser("board").set_defaults(func=cmd_board)
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        args.func(args)
    except SpecxError as e:
        print(str(e), file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
