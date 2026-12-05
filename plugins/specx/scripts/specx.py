#!/usr/bin/env python3
"""SpecX command line tool. Standard library only; POSIX (uses fcntl for the task lock).

Commands:
  settings   check and print .specx/settings.json
  scaffold   create the .specx layout from the plugin, never overwrite a file
  gitignore  write the managed .gitignore block for the commit choice
  validate   check tasks.json against the specs and the dependency graph
  wave       print the tasks that can be built now, as JSON
  task set   update one task, validate, log the change, and re-render the board
  render     copy the board page and write .specx/board/tasks.json
  board      serve the board on 127.0.0.1:8787 and save moves from it
"""
import argparse
import errno
import fcntl
import json
import os
import re
import shutil
import sys
import traceback
from datetime import datetime, timezone
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlsplit

PLUGIN = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
STATUSES = ("draft", "todo", "in-progress", "blocked", "in-review", "done", "cancelled")
PRIORITIES = ("urgent", "high", "medium", "low")
TYPES = ("feature", "bug", "chore", "spike")
ID_RE = re.compile(r"^[A-Z0-9][A-Z0-9._-]*$")
GATE_BEGIN = "# >>> specx (managed by SpecX; do not edit this block)"
GATE_END = "# <<< specx (managed by SpecX)"
ROLES = ("planner", "executor", "verifier")
LEVELS = ("minimal", "balanced", "full")
BOARD_PORT = 8787
ALLOWED_ORIGINS = (f"http://localhost:{BOARD_PORT}", f"http://127.0.0.1:{BOARD_PORT}")
ALLOWED_HOSTS = (f"localhost:{BOARD_PORT}", f"127.0.0.1:{BOARD_PORT}")
MAX_BODY = 4096
BOARD_FILES = {"/": "index.html", "/index.js": "index.js", "/tasks.json": "tasks.json"}
BOARD_HEADERS = (
    ("Content-Security-Policy", "default-src 'none'; script-src 'self'; style-src 'self' 'unsafe-inline'; "
                                "connect-src 'self'; base-uri 'none'; frame-ancestors 'none'"),
    ("X-Content-Type-Options", "nosniff"),
    ("Cross-Origin-Resource-Policy", "same-origin"),
)


class SpecxError(Exception):
    """A check failed. The message is shown to the user."""


def now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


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
    sources = [(os.path.join(PLUGIN, "rules", "RULES.md"), os.path.join(base, "RULES.md"))]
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
        block = [GATE_BEGIN, ".specx/worktrees/", ".specx/board/", GATE_END]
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


def write_json_atomic(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
        f.write("\n")
    os.replace(tmp, path)


def problems(root, data):
    """Return a list of problem strings; empty means valid."""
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


def cmd_task_set(args):
    if args.status is not None and args.status not in STATUSES:
        raise SpecxError(f"status must be one of: {', '.join(STATUSES)}.")
    if args.priority is not None and args.priority not in PRIORITIES:
        raise SpecxError(f"priority must be one of: {', '.join(PRIORITIES)}.")
    if args.rank is not None and not (re.fullmatch(r"[0-9]+", args.rank) and int(args.rank) >= 1):
        raise SpecxError("rank must be a whole number from 1.")
    os.makedirs(specx_dir(args.root), exist_ok=True)
    lock_path = os.path.join(specx_dir(args.root), ".tasks.lock")
    with open(lock_path, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read_tasks(args.root)
        task = next((t for t in data["tasks"] if t.get("id") == args.id), None)
        if task is None:
            raise SpecxError(f"{args.id} is not in tasks.json.")
        changes = {}
        if args.status is not None:
            changes["status"] = args.status
        if args.priority is not None:
            changes["priority"] = args.priority
        if args.rank is not None:
            changes["rank"] = int(args.rank)
        for key in ("agent", "branch", "pr", "note"):
            value = getattr(args, key)
            if value is not None:
                changes["log" if key == "note" else key] = value
        if not changes:
            raise SpecxError("Nothing to change. Pass --status, --agent, --branch, --pr, or --note.")
        for key, value in changes.items():
            if key == "log":
                task.setdefault("log", []).append({"time": now(), "text": value})
            else:
                task[key] = value
        task["updated"] = now()
        found = problems(args.root, data)
        if found:
            raise SpecxError("\n".join(found))
        write_json_atomic(os.path.join(specx_dir(args.root), "tasks.json"), data)
    render(args.root)
    print(json.dumps(task, indent=2, ensure_ascii=False))


class MoveError(SpecxError):
    """A move was refused. http_status and code follow the HTTP error catalog (task-board spec §6.3)."""

    def __init__(self, http_status, code, message):
        super().__init__(message)
        self.http_status = http_status
        self.code = code


def _rank_order(tasks):
    """Return tasks in rank order, with unranked tasks last in file order."""
    pos = {id(t): i for i, t in enumerate(tasks)}
    return sorted(tasks, key=lambda t: (t.get("rank") is None, t.get("rank") or 0, pos[id(t)]))


def _band(tasks, status, priority):
    return _rank_order([t for t in tasks if t.get("status") == status and t.get("priority", "medium") == priority])


def _spec_approved(root, task):
    """Return True when the task's spec file has status: approved in its frontmatter."""
    spec = task.get("spec")
    if not isinstance(spec, str):
        return False
    path = os.path.join(specx_dir(root), spec)
    if not os.path.isfile(path):
        return False
    with open(path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    if not lines or lines[0].strip() != "---":
        return False
    end = next((i for i in range(1, len(lines)) if lines[i].strip() == "---"), None)
    return end is not None and "status: approved" in (line.strip() for line in lines[1:end])


def move_task(root, task_id, priority=None, rank=None, status=None, via=None):
    """Move a task by band (priority and rank) or to To do (status todo). Raises MoveError when refused."""
    form_error = "Send priority and rank, or status todo."
    if status is None and (priority is None or rank is None):
        raise MoveError(400, "invalid_input", form_error)
    if status is not None and (priority is not None or rank is not None):
        raise MoveError(400, "invalid_input", form_error)
    if status is None:
        if priority not in PRIORITIES:
            raise MoveError(400, "invalid_input", f"priority must be one of: {', '.join(PRIORITIES)}.")
        if type(rank) is not int or rank < 1:
            raise MoveError(400, "invalid_input", "rank must be a whole number from 1.")
    os.makedirs(specx_dir(root), exist_ok=True)
    lock_path = os.path.join(specx_dir(root), ".tasks.lock")
    with open(lock_path, "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        data = read_tasks(root)
        tasks = data["tasks"]
        task = next((t for t in tasks if t.get("id") == task_id), None)
        if task is None:
            raise MoveError(404, "unknown_task", f"Task {task_id} is not in tasks.json.")
        if task.get("status") in ("done", "cancelled"):
            raise MoveError(409, "move_refused", "Done and cancelled tasks do not move.")
        old = {id(t): (t.get("status"), t.get("priority", "medium"), t.get("rank")) for t in tasks}
        if status is not None:
            if status != "todo":
                raise MoveError(409, "move_refused", "Status changes use the command line.")
            if task.get("status") != "draft" or not _spec_approved(root, task):
                raise MoveError(409, "move_refused", "Only a draft task with an approved spec can move to To do.")
            # BOARD-D9: keep the priority, append to the end of the To do band, renumber the draft band.
            priority_now = task.get("priority", "medium")
            drafts = [t for t in _band(tasks, "draft", priority_now) if t is not task]
            for i, t in enumerate(drafts, 1):
                t["rank"] = i
            task["rank"] = len(_band(tasks, "todo", priority_now)) + 1
            task["status"] = "todo"
        else:
            # Renumber the source band without the task, then insert the task at its position.
            source = [t for t in _band(tasks, task["status"], task.get("priority", "medium")) if t is not task]
            for i, t in enumerate(source, 1):
                t["rank"] = i
            members = [t for t in _band(tasks, task["status"], priority) if t is not task]
            if not 1 <= rank <= len(members) + 1:
                raise MoveError(400, "invalid_input", "rank is out of range.")
            members.insert(rank - 1, task)
            task["priority"] = priority
            for i, t in enumerate(members, 1):
                t["rank"] = i
        stamp = now()
        changed = False
        for t in tasks:
            before = old[id(t)]
            after = (t.get("status"), t.get("priority", "medium"), t.get("rank"))
            for field, a, b in zip(("status", "priority", "rank"), before, after):
                if a != b:
                    changed = True
                    text = f"{field}: {a if a is not None else 'none'} -> {b}"
                    if via == "board":
                        text += " (board)"
                    t.setdefault("log", []).append({"time": stamp, "text": text})
        if not changed:
            return task
        task["updated"] = stamp
        found = problems(root, data)
        if found:
            problems_text = "; ".join(p.rstrip(".") for p in found)
            raise MoveError(409, "move_refused", f"The move would make tasks.json invalid: {problems_text}.")
        write_json_atomic(os.path.join(specx_dir(root), "tasks.json"), data)
    render(root)
    return task


def render(root):
    """Copy the prebuilt board page and write the task data as tasks.json for the page to read."""
    data = read_tasks(root)
    board = os.path.join(specx_dir(root), "board")
    os.makedirs(board, exist_ok=True)
    for name in ("index.html", "index.js"):
        shutil.copyfile(os.path.join(PLUGIN, "board", name), os.path.join(board, name))
    payload = {"generatedAt": now(), "tasks": data["tasks"]}
    write_json_atomic(os.path.join(board, "tasks.json"), payload)
    return os.path.join(board, "index.html")


def cmd_render(args):
    print("board: " + render(args.root))


class BoardHandler(BaseHTTPRequestHandler):
    """Serves the board files and the move route. Every answer has the headers of BOARD-R26."""

    server_version = "specx-board"
    sys_version = ""

    def log_message(self, fmt, *args):
        pass  # each handler writes its own line

    def _send(self, status, data, content_type, task_id=None):
        if isinstance(data, str):
            data = data.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        for name, value in BOARD_HEADERS:
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(data)
        line = f"{self.command} {urlsplit(self.path).path} {status}" + (f" {task_id}" if task_id else "")
        print(line, flush=True)

    def _error(self, status, code, message, task_id=None):
        body = json.dumps({"error": {"code": code, "message": message}}, ensure_ascii=False)
        self._send(status, body, "application/json; charset=utf-8", task_id)

    def _guard(self):
        """Return True when the Host and Origin headers are allowed (BOARD-R21, BOARD-R22)."""
        origin = self.headers.get("Origin")
        bad_origin = origin is not None and origin not in ALLOWED_ORIGINS
        missing_origin = self.command == "POST" and origin is None
        if self.headers.get("Host") not in ALLOWED_HOSTS or bad_origin or missing_origin:
            shown = (origin or "").replace("\r", "").replace("\n", "")[:200]
            print(f"denied {self.command} {self.path} origin={shown}", file=sys.stderr, flush=True)
            self._error(403, "forbidden_origin", "Requests must come from the board page.")
            return False
        return True

    def _run(self, action):
        """Run one request. An unexpected error gives the generic 500 answer (BOARD-R29)."""
        try:
            action()
        except Exception:
            traceback.print_exc()
            self._error(500, "internal_error", "The board could not save the change.")

    def _get(self):
        if not self._guard():
            return
        name = BOARD_FILES.get(urlsplit(self.path).path)
        if name is None:
            return self._error(404, "not_found", "Not found.")
        with open(os.path.join(self.server.board_dir, name), "rb") as f:
            data = f.read()
        kinds = {".html": "text/html; charset=utf-8", ".js": "application/javascript; charset=utf-8",
                 ".json": "application/json; charset=utf-8"}
        kind = kinds[os.path.splitext(name)[1]]
        self._send(200, data, kind)

    def _post(self):
        if not self._guard():
            return
        match = re.fullmatch(r"/api/tasks/([^/]+)/move", urlsplit(self.path).path)
        if match is None:
            return self._error(404, "not_found", "Not found.")
        task_id = match.group(1)
        if self.headers.get("Content-Type", "").split(";")[0].strip().lower() != "application/json":
            return self._error(415, "unsupported_media_type", "Send the request as application/json.")
        length = self.headers.get("Content-Length", "0")
        if not length.isdigit():
            return self._error(400, "invalid_input", "The request is not valid JSON.")
        if int(length) > MAX_BODY:
            return self._error(413, "body_too_large", "The request is larger than 4096 bytes.")
        try:
            body = json.loads(self.rfile.read(int(length)).decode("utf-8"))
        except (ValueError, UnicodeDecodeError):
            return self._error(400, "invalid_input", "The request is not valid JSON.", task_id)
        form_error = "Send priority and rank, or status todo."
        if not isinstance(body, dict) or set(body) not in ({"status"}, {"priority", "rank"}):
            return self._error(400, "invalid_input", form_error, task_id)
        try:
            task = move_task(self.server.specx_root, task_id, via="board", **body)
        except MoveError as e:
            return self._error(e.http_status, e.code, str(e), task_id)
        self._send(200, json.dumps({"task": task}, ensure_ascii=False), "application/json; charset=utf-8", task_id)

    def _not_allowed(self):
        self._error(405, "method_not_allowed", "Use GET or POST.")

    def do_GET(self):
        self._run(self._get)

    def do_POST(self):
        self._run(self._post)

    do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _not_allowed


def make_board_server(root):
    """Bind 127.0.0.1 on BOARD_PORT. Raise SpecxError when the port is in use."""
    try:
        httpd = HTTPServer(("127.0.0.1", BOARD_PORT), BoardHandler)
    except OSError as e:
        if e.errno == errno.EADDRINUSE:
            raise SpecxError(f"Port {BOARD_PORT} is in use. Stop the other process and run again.")
        raise
    httpd.specx_root = os.path.abspath(root)
    httpd.board_dir = os.path.join(specx_dir(root), "board")
    return httpd


def cmd_board(args):
    render(args.root)
    httpd = make_board_server(args.root)
    print(f"Board: http://localhost:{BOARD_PORT}/", flush=True)
    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        httpd.server_close()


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
    sub.add_parser("render").set_defaults(func=cmd_render)
    sub.add_parser("board").set_defaults(func=cmd_board)
    t = sub.add_parser("task")
    ts = t.add_subparsers(dest="task_command", required=True)
    s = ts.add_parser("set")
    s.add_argument("id")
    s.add_argument("--status")
    s.add_argument("--priority")
    s.add_argument("--rank")
    s.add_argument("--agent")
    s.add_argument("--branch")
    s.add_argument("--pr")
    s.add_argument("--note")
    s.set_defaults(func=cmd_task_set)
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
