#!/usr/bin/env python3
import argparse
import errno
import json
import sys
import threading
import webbrowser
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

DEFAULT_PORT = 4517
MAX_BODY_BYTES = 1_000_000
PAGE_PATH = Path(__file__).resolve().parent.parent / "template" / "ci-board.html"
VIEWS = ("cards", "row", "checks", "signal")
PICK_VIEWS = ("cards", "row", "checks")
SIGNAL_PARTS = ("tool", "runs", "starts")
NODE_KINDS = ("trigger", "gate")
NODE_CHANGES = ("new", "changed")
NODE_LANES = ("pr", "other", "off")
TITLE_LIMITS = {"cards": 48, "row": 36, "checks": 36, "signal": 24}
OPTION_COUNT_LIMITS = {"cards": 8, "row": 4, "checks": 6, "signal": 4}


def quote(value):
    return json.dumps(value)


def at(*names):
    return ": ".join(name for name in names if name)


def is_number(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def is_empty(value):
    return value is None or value == "" or value == [] or value == {}


def known(value, names):
    return isinstance(value, str) and value in names


class Problems:
    def __init__(self):
        self.lines = []

    def add(self, location, text):
        self.lines.append(at(location, text))

    def require(self, location, item, keys):
        for key in keys:
            if is_empty(item.get(key)):
                self.add(location, f"{key} is missing or empty")

    def number(self, location, item, key, name=None):
        value = item.get(key)
        if value is not None and not is_number(value):
            self.add(location, f"{name or key} {quote(value)} is not a number or null")

    def at_most(self, location, item, key, limit):
        value = item.get(key)
        if isinstance(value, str) and len(value) > limit:
            self.add(location, f"{key} is {len(value)} characters: {limit} at most")

    def one_of(self, location, item, key, names):
        value = item.get(key)
        if key in item and not known(value, names):
            self.add(location, f"{key} {quote(value)} is not one of {', '.join(names)}")

    def link(self, location, item, key):
        if key not in item:
            return
        link = item[key]
        if not isinstance(link, dict):
            self.add(location, f"{key} is not an object")
            return
        url = link.get("url")
        if not isinstance(url, str) or not url.startswith(("https://", "http://")):
            self.add(location, f"{key}.url {quote(url)} does not start with https:// or http://")
        self.at_most(at(location, key), link, "label", 24)

    def entries(self, location, key, value, kind):
        if value is None:
            return []
        if not isinstance(value, list):
            self.add(location, f"{key} is not a list")
            return []
        named = []
        for index, item in enumerate(value):
            if isinstance(item, dict):
                named.append((entry_name(kind, item, index), item))
            else:
                self.add(at(location, f"{kind} #{index + 1}"), "is not an object")
        return named

    def unique(self, location, named, kind):
        seen = set()
        for name, item in named:
            ident = item.get("id")
            if is_empty(ident):
                continue
            if not isinstance(ident, str):
                self.add(at(location, name), f"id {quote(ident)} is not a string")
                continue
            if ident in seen:
                self.add(location, f"duplicate {kind} id {quote(ident)}")
            seen.add(ident)
        return seen


def entry_name(kind, item, index):
    ident = item.get("id")
    if isinstance(ident, str) and ident:
        return f"{kind} {quote(ident)}"
    return f"{kind} #{index + 1}"


def validate(board):
    problems = Problems()
    if not isinstance(board, dict):
        problems.add("", "the board is not a JSON object")
        return problems.lines
    check_meta(problems, board.get("meta"))
    section_ids = check_sections(problems, board.get("sections"))
    node_ids = check_pipeline(problems, board.get("pipeline"))
    options_by_part = check_decisions(problems, board.get("decisions"), section_ids, node_ids)
    check_opens(problems, board.get("opens"), options_by_part)
    settled = problems.entries("", "settled", board.get("settled"), "settled")
    for name, item in settled:
        problems.require(name, item, ("id", "title", "fact"))
        problems.at_most(name, item, "title", 48)
        problems.at_most(name, item, "fact", 110)
        problems.at_most(name, item, "today", 80)
        if "kept" in item and not isinstance(item["kept"], bool):
            problems.add(name, "kept is not true or false")
        if item.get("kept") is True and is_empty(item.get("today")):
            problems.add(name, "kept is true, but today is missing: say what stays as it is today")
    problems.unique("", settled, "settled")
    return problems.lines


def check_meta(problems, meta):
    if not isinstance(meta, dict):
        if meta is not None:
            problems.add("meta", "is not an object")
        meta = {}
    problems.require("meta", meta, ("repo", "base", "round", "runsPerMonth", "unit"))
    problems.number("meta", meta, "rate")
    problems.at_most("meta", meta, "exposure", 120)
    today = meta.get("today")
    if not isinstance(today, dict):
        if today is not None:
            problems.add("meta", "today is not an object")
        today = {}
    for key in ("seconds", "minutes"):
        if is_empty(today.get(key)):
            problems.add("meta", f"today.{key} is missing or empty")
        else:
            problems.number("meta", today, key, f"today.{key}")


def check_sections(problems, sections):
    named = problems.entries("", "sections", sections, "section")
    for name, section in named:
        problems.require(name, section, ("id", "title"))
        problems.at_most(name, section, "title", 28)
        problems.at_most(name, section, "intro", 100)
    return problems.unique("", named, "section")


def check_decisions(problems, decisions, section_ids, node_ids):
    named = problems.entries("", "decisions", decisions, "decision")
    options_by_part = {}
    for name, decision in named:
        problems.require(name, decision, ("id", "section", "title", "short", "fact", "view", "parts"))
        problems.at_most(name, decision, "short", 22)
        problems.at_most(name, decision, "title", TITLE_LIMITS.get(decision.get("view"), 48))
        problems.at_most(name, decision, "fact", 80)
        problems.at_most(name, decision, "catches", 140)
        section = decision.get("section")
        if not is_empty(section) and not known(section, section_ids):
            problems.add(name, f"section {quote(section)} is not a section")
        view = decision.get("view")
        if not is_empty(view) and not known(view, VIEWS):
            problems.add(name, f"view {quote(view)} is not one of {', '.join(VIEWS)}")
        problems.link(name, decision, "learn")
        decision_nodes = decision.get("nodes", [])
        if not isinstance(decision_nodes, list):
            problems.add(name, "nodes is not a list")
        else:
            for node_id in decision_nodes:
                if not known(node_id, node_ids):
                    problems.add(name, f"nodes: {quote(node_id)} is not a pipeline node")
        parts = problems.entries(name, "parts", decision.get("parts"), "part")
        part_options = {}
        for part_name, part in parts:
            option_ids = check_part(problems, at(name, part_name), part, view, node_ids)
            part_id = part.get("id")
            if isinstance(part_id, str):
                part_options.setdefault(part_id, option_ids)
        if view == "signal" and parts and "runs" not in part_options:
            problems.add(name, "a signal row has no runs part: runs holds the option that keeps the row as it is today")
        problems.unique(name, parts, "part")
        decision_id = decision.get("id")
        if isinstance(decision_id, str):
            options_by_part.setdefault(decision_id, part_options)
    problems.unique("", named, "decision")
    rounds = {decision["id"]: decision.get("round", 1) for _, decision in named if isinstance(decision.get("id"), str)}
    for name, decision in named:
        needs = decision.get("needs", [])
        if not isinstance(needs, list):
            problems.add(name, "needs is not a list")
            continue
        asked = decision.get("round", 1)
        for needed in needs:
            if not known(needed, rounds):
                problems.add(name, f"needs: {quote(needed)} is not a decision")
            elif not is_number(asked) or not is_number(rounds[needed]) or rounds[needed] >= asked:
                problems.add(name, f"needs: {quote(needed)} is asked in the same round or later: ask this decision one round later")
    return options_by_part


def check_part(problems, location, part, view, node_ids):
    problems.require(location, part, ("id", "options"))
    part_id = part.get("id")
    if isinstance(part_id, str) and part_id:
        if view == "signal" and part_id not in SIGNAL_PARTS:
            problems.add(location, "a signal part id is not one of tool, runs, starts")
        if view in PICK_VIEWS and part_id != "pick":
            problems.add(location, f"a {view} part id is not pick")
    options = problems.entries(location, "options", part.get("options"), "option")
    option_limit = OPTION_COUNT_LIMITS.get(view, 8)
    if len(options) > option_limit:
        problems.add(location, f"has {len(options)} options: {option_limit} at most in a {view} decision")
    for option_name, option in options:
        option_location = at(location, option_name)
        problems.require(option_location, option, ("id", "label", "desc"))
        problems.at_most(option_location, option, "label", 26 if view == "cards" else 20)
        problems.at_most(option_location, option, "desc", 120)
        problems.at_most(option_location, option, "meta", 44)
        problems.at_most(option_location, option, "note", 120)
        problems.link(option_location, option, "link")
        if "effect" in option:
            check_effect(problems, option_location, option["effect"], node_ids)
    option_ids = problems.unique(location, options, "option")
    multi = part.get("multi") is True
    if "rec" in part:
        check_choice(problems, location, "rec", part["rec"], option_ids, multi)
    else:
        problems.add(location, "rec is missing: write rec: null for no safe default")
    if "today" in part:
        check_choice(problems, location, "today", part["today"], option_ids, multi)
    elif not (view == "signal" and part_id in ("tool", "starts")):
        problems.add(location, "today is missing: name the option that keeps today's setup, or add one that changes nothing")
    if "picked" in part:
        check_choice(problems, location, "picked", part["picked"], option_ids, multi)
    return option_ids


def check_choice(problems, location, key, value, option_ids, multi):
    if value is None and (key == "rec" or (key == "picked" and not multi)):
        return
    if multi and not isinstance(value, list):
        problems.add(location, f"{key} {quote(value)} is not a list on a multi part")
        return
    if multi and key in ("rec", "today") and not value:
        problems.add(location, f'{key} is an empty list: give an option such as "no one" for the empty choice' + (", or write rec: null" if key == "rec" else ""))
        return
    for choice in value if multi else [value]:
        if not known(choice, option_ids):
            problems.add(location, f"{key} {quote(choice)} is not one of its options")


def check_effect(problems, location, effect, node_ids):
    if not isinstance(effect, dict):
        problems.add(location, "effect is not an object")
        return
    problems.number(location, effect, "rate", "effect.rate")
    added = effect.get("add", {})
    if not isinstance(added, dict):
        problems.add(location, "effect.add is not an object")
    else:
        for node_id, seconds in added.items():
            if node_id not in node_ids:
                problems.add(location, f"effect.add: {quote(node_id)} is not a pipeline node")
            if not is_number(seconds):
                problems.add(location, f"effect.add: {quote(node_id)} is not a number of seconds")
    edges = effect.get("edges", [])
    if not isinstance(edges, list):
        problems.add(location, "effect.edges is not a list")
    else:
        for edge in edges:
            if not isinstance(edge, list) or len(edge) != 2:
                problems.add(location, "effect.edges: an edge is not a [from, to] pair")
            else:
                for end in edge:
                    if not known(end, node_ids):
                        problems.add(location, f"effect.edges: {quote(end)} is not a pipeline node")
    nodes = effect.get("nodes", {})
    if not isinstance(nodes, dict):
        problems.add(location, "effect.nodes is not an object")
        return
    for node_id, fields in nodes.items():
        node_location = at(location, f"effect node {quote(node_id)}")
        if node_id not in node_ids:
            problems.add(node_location, "is not a pipeline node")
        if isinstance(fields, dict):
            check_node_fields(problems, node_location, fields)
        else:
            problems.add(node_location, "is not an object")


def check_node_fields(problems, location, fields):
    problems.one_of(location, fields, "change", NODE_CHANGES)
    problems.one_of(location, fields, "lane", NODE_LANES)
    problems.number(location, fields, "seconds")
    problems.number(location, fields, "perMinute")
    if "minutes" in fields:
        problems.add(location, "minutes: leave it out. The page counts minutes from seconds and perMinute")


def check_opens(problems, opens, options_by_part):
    for name, item in problems.entries("", "opens", opens, "open"):
        problems.at_most(name, item, "title", 48)
        problems.at_most(name, item, "hangs", 64)
        if "when" not in item:
            continue
        when = item["when"]
        if not isinstance(when, dict):
            problems.add(name, "when is not an object")
            continue
        decision_id = when.get("decision")
        part_id = when.get("part")
        option_ids = when.get("option")
        if not isinstance(option_ids, list):
            option_ids = [] if option_ids is None else [option_ids]
        if not known(decision_id, options_by_part):
            problems.add(name, f"when.decision {quote(decision_id)} is not a decision")
        elif not known(part_id, options_by_part[decision_id]):
            problems.add(name, f"when.part {quote(part_id)} is not a part of decision {quote(decision_id)}")
        else:
            for option_id in option_ids:
                if not known(option_id, options_by_part[decision_id][part_id]):
                    problems.add(name, f"when.option {quote(option_id)} is not an option of part {quote(part_id)}")


def check_pipeline(problems, pipeline):
    if not isinstance(pipeline, dict):
        if pipeline is not None:
            problems.add("pipeline", "is not an object")
        return set()
    columns = problems.entries("pipeline", "columns", pipeline.get("columns"), "column")
    for name, column in columns:
        problems.at_most(at("pipeline", name), column, "label", 16)
    column_ids = problems.unique("pipeline", columns, "column")
    nodes = problems.entries("pipeline", "nodes", pipeline.get("nodes"), "node")
    for name, node in nodes:
        location = at("pipeline", name)
        problems.require(location, node, ("id", "col", "name", "does"))
        problems.at_most(location, node, "name", 16)
        problems.at_most(location, node, "does", 36)
        column = node.get("col")
        if not is_empty(column) and not known(column, column_ids):
            problems.add(location, f"col {quote(column)} is not a column")
        problems.one_of(location, node, "kind", NODE_KINDS)
        check_node_fields(problems, location, node)
    node_ids = problems.unique("pipeline", nodes, "node")
    edges = pipeline.get("edges")
    if edges is None:
        return node_ids
    if not isinstance(edges, list):
        problems.add("pipeline", "edges is not a list")
        return node_ids
    for index, edge in enumerate(edges):
        if not isinstance(edge, list) or len(edge) != 2:
            problems.add(at("pipeline", f"edge #{index + 1}"), "is not a [from, to] pair")
            continue
        location = at("pipeline", f"edge {quote(edge[0])} -> {quote(edge[1])}")
        for end in edge:
            if not known(end, node_ids):
                problems.add(location, f"{quote(end)} is not a node")
    return node_ids


def make_handler(board, board_path):
    board_body = json.dumps(board).encode("utf-8")
    board_round = board["meta"]["round"]
    lock = threading.Lock()
    answered = False

    class BoardHandler(BaseHTTPRequestHandler):
        def log_message(self, format, *args):
            pass

        def send_error(self, code, message=None, explain=None):
            if code == 501:
                code, message, explain = 404, None, None
            super().send_error(code, message, explain)

        def send_body(self, status, content_type, body):
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def send_json(self, status, value):
            self.send_body(status, "application/json", json.dumps(value).encode("utf-8"))

        def route(self):
            return self.path.split("?", 1)[0]

        def do_GET(self):
            route = self.route()
            if route == "/":
                try:
                    page = PAGE_PATH.read_bytes()
                except OSError as error:
                    self.send_json(500, {"ok": False, "error": f"cannot read {PAGE_PATH}: {error.strerror}"})
                    return
                self.send_body(200, "text/html; charset=utf-8", page)
            elif route == "/data":
                self.send_body(200, "application/json", board_body)
            else:
                self.send_json(404, {"ok": False, "error": "not found"})

        def do_POST(self):
            nonlocal answered
            if self.route() != "/answers":
                self.send_json(404, {"ok": False, "error": "not found"})
                return
            answers, error = self.read_answers()
            if error:
                self.send_json(400, {"ok": False, "error": error})
                return
            with lock:
                if answered:
                    self.send_json(409, {"ok": False, "error": "this round is already answered"})
                    return
                text = json.dumps(answers, indent=2)
                filename = f"answers-{board_round}.json"
                try:
                    target = board_path.with_name(filename)
                    target.write_text(text + "\n", encoding="utf-8")
                except (OSError, ValueError) as write_error:
                    self.send_json(500, {"ok": False, "error": f"cannot write {filename}: {write_error}"})
                    return
                answered = True
            try:
                self.send_json(200, {"ok": True})
                self.wfile.flush()
            finally:
                try:
                    print(text, flush=True)
                finally:
                    self.server.shutdown()

        def read_answers(self):
            try:
                length = int(self.headers.get("Content-Length", ""))
            except ValueError:
                return None, "invalid or missing Content-Length"
            if length < 0:
                return None, "Content-Length is negative"
            if length > MAX_BODY_BYTES:
                return None, f"the body is larger than {MAX_BODY_BYTES} bytes"
            try:
                body = self.rfile.read(length)
                if len(body) != length:
                    return None, "the body is shorter than Content-Length"
                answers = json.loads(body, parse_constant=invalid_json_constant)
            except (ValueError, RecursionError):
                return None, "the body is not JSON"
            if not isinstance(answers, dict):
                return None, "the body is not a JSON object"
            sent_round = answers.get("round")
            if isinstance(sent_round, bool) != isinstance(board_round, bool) or sent_round != board_round:
                return None, f"round is {quote(sent_round)}, but this board is round {quote(board_round)}"
            if not isinstance(answers.get("answers"), dict):
                return None, "answers is not an object"
            return answers, None

    return BoardHandler


def serve(board, board_path, port, open_browser):
    handler = make_handler(board, board_path)
    try:
        server = ThreadingHTTPServer(("127.0.0.1", port), handler)
    except OSError as error:
        if error.errno == errno.EADDRINUSE:
            print(f"port {port} is in use: stop the other board, or pass --port", file=sys.stderr)
            return 2
        print(f"cannot listen on 127.0.0.1:{port}: {error.strerror}", file=sys.stderr)
        return 1
    url = f"http://127.0.0.1:{server.server_port}/"
    with server:
        print(f"Board: {url}", file=sys.stderr, flush=True)
        if open_browser:
            threading.Thread(target=webbrowser.open, args=(url,), daemon=True).start()
        server.serve_forever()
    return 0


def invalid_json_constant(value):
    raise ValueError(f"{value} is not JSON")


def load_board(path):
    try:
        raw = path.read_bytes()
    except OSError as error:
        print(f"cannot read {path}: {error.strerror}", file=sys.stderr)
        sys.exit(1)
    try:
        return json.loads(raw, parse_constant=invalid_json_constant)
    except (ValueError, RecursionError) as error:
        print(f"{path} is not JSON: {error}", file=sys.stderr)
        sys.exit(1)


def parse_args(argv):
    parser = argparse.ArgumentParser(
        prog="board.py",
        description="Check a decisions board, serve it on 127.0.0.1, and wait for the answers.",
    )
    parser.add_argument("board", type=Path, help="the board.json file")
    parser.add_argument("--check", action="store_true", help="check the data, print the problems, and exit")
    parser.add_argument("--port", type=int, default=DEFAULT_PORT, help=f"the port to serve on (default {DEFAULT_PORT})")
    parser.add_argument("--no-open", action="store_true", help="do not open a browser")
    args = parser.parse_args(argv)
    if not 0 <= args.port <= 65535:
        parser.error("--port must be between 0 and 65535")
    return args


def count(items):
    return len(items) if isinstance(items, list) else 0


def main(argv):
    args = parse_args(argv)
    board = load_board(args.board)
    problems = validate(board)
    if problems:
        for line in problems:
            print(line, file=sys.stderr)
        noun = "problem" if len(problems) == 1 else "problems"
        print(f"{len(problems)} {noun} in {args.board}", file=sys.stderr)
        return 1
    if args.check:
        pipeline = board.get("pipeline")
        nodes = pipeline.get("nodes") if isinstance(pipeline, dict) else None
        print(f"ok: {count(board.get('decisions'))} decisions, {count(nodes)} nodes")
        return 0
    return serve(board, args.board, args.port, not args.no_open)


if __name__ == "__main__":
    try:
        sys.exit(main(sys.argv[1:]))
    except KeyboardInterrupt:
        sys.exit(130)
