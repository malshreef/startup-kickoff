#!/usr/bin/env python3
"""Tracks an epic. A story is done only when its checks have passed, its code is merged,
and the founder has accepted it if it is something they can see or try."""
import argparse
import csv
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BASE_CHECKS = ["qa", "review"]
EXTRA_CHECKS = ["design", "data", "domain", "security", "accept"]
MAX_FAILS = 3
COLUMNS = ["Issue Type", "Issue ID", "Summary", "Description", "Acceptance Criteria", "Priority", "Release", "Parent", "Labels"]


def state_path(epic):
    return ROOT / "epics" / f"{epic}.json"


def load(epic):
    path = state_path(epic)
    if not path.exists():
        sys.exit(f"{epic} has not been started")
    return json.loads(path.read_text(encoding="utf-8"))


def save(state):
    path = state_path(state["epic"])
    path.parent.mkdir(exist_ok=True)
    path.write_text(json.dumps(state, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_backlog():
    path = ROOT / "docs" / "backlog.csv"
    if not path.exists():
        sys.exit("docs/backlog.csv does not exist yet")
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [c for c in COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            sys.exit(f"docs/backlog.csv has no column {', '.join(missing)}")
        return [{k: (v or "").strip() for k, v in row.items() if k} for row in reader]


def lint():
    """Finds backlog mistakes that would make an epic start wrongly."""
    rows, problems, seen = read_backlog(), [], set()
    epics = {r["Issue ID"] for r in rows if r["Issue Type"] == "Epic"}
    for n, r in enumerate(rows, 1):
        name = r["Issue ID"] or f"row {n}"
        if not r["Issue ID"]:
            problems.append(f"{name}: no Issue ID")
        elif name in seen:
            problems.append(f"{name}: used twice")
        seen.add(name)
        if not r["Summary"]:
            problems.append(f"{name}: no summary")
        if r["Issue Type"] == "Story":
            if r["Parent"] not in epics:
                problems.append(f"{name}: parent {r['Parent'] or '(none)'} is not an epic")
            for column in ("Acceptance Criteria", "Release"):
                if not r[column]:
                    problems.append(f"{name}: no {column.lower()}")
        elif r["Issue Type"] != "Epic":
            problems.append(f"{name}: issue type must be Epic or Story")
    for epic in sorted(epics - {r["Parent"] for r in rows}):
        problems.append(f"{epic}: has no stories")
    if problems:
        sys.exit("\n".join(problems))
    print(f"Backlog is sound: {len(epics)} epics, {len(rows) - len(epics)} stories")


def in_release(value, release):
    """'MVP (template) / v1' belongs to both MVP and v1."""
    return any(part.split()[0].lower() == release.lower() for part in value.split("/") if part.strip())


def waiting(story):
    """The team's own checks that have not passed yet. The founder's acceptance is not one of them."""
    return [c for c in story["required"] if c != "accept" and c not in story["passed"]]


def status(story):
    if story["blocked"]:
        return "blocked"
    if not waiting(story):
        if "accept" in story["required"] and "accept" not in story["passed"]:
            return "waiting for you"
        return "done" if story.get("merged") else "in review"
    if story.get("ready") or story["passed"]:
        return "in review"
    return "in progress" if story["log"] else "to do"


def log(story, event, note):
    now = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M")
    story["log"].append({"at": now, "event": event, "note": note})


def start(args):
    if state_path(args.epic).exists():
        sys.exit(f"{args.epic} is already started; continue from epics/{args.epic}.json")
    rows = [r for r in read_backlog() if r["Parent"] == args.epic and in_release(r["Release"], args.release)]
    if not rows:
        sys.exit(f"No {args.release} stories found for {args.epic}")
    stories = {
        r["Issue ID"]: {
            "summary": r["Summary"],
            "criteria": r["Acceptance Criteria"],
            "release": r["Release"],
            "required": list(BASE_CHECKS),
            "passed": {},
            "ready": False,
            "merged": "",
            "fails": 0,
            "blocked": "",
            "log": [],
        }
        for r in rows
    }
    return {"epic": args.epic, "release": args.release, "stories": stories}


def board(state):
    print(f"{state['epic']} ({state['release']})")
    for key, s in state["stories"].items():
        left = waiting(s)
        if status(s) == "waiting for you":
            detail = "the founder has to accept it"
        else:
            detail = s["blocked"] or (f"waiting for {', '.join(left)}" if left else "" if s.get("merged") else "not merged yet")
        print(f"  {key:8} {status(s):15} {s['summary']}" + (f"  [{detail}]" if detail else ""))
    stories = state["stories"].values()
    passed = sum(not s["blocked"] and not waiting(s) for s in stories)
    print(f"  {passed} of {len(stories)} passed the team's checks, {sum(status(s) == 'done' for s in stories)} done")
    return passed == len(stories)


def main():
    for stream in (sys.stdout, sys.stderr):
        stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("lint", help="check docs/backlog.csv for mistakes")
    p = sub.add_parser("start")
    p.add_argument("epic")
    p.add_argument("--release", default="MVP")
    sub.add_parser("board", help="show every story").add_argument("epic")
    sub.add_parser("check", help="succeeds when every story has passed the team's checks").add_argument("epic")
    p = sub.add_parser("merged", help="record that the epic's code is in the main branch")
    p.add_argument("epic"), p.add_argument("--evidence", required=True)
    p = sub.add_parser("begin", help="building has started")
    p.add_argument("epic"), p.add_argument("story")
    p = sub.add_parser("ready", help="the build is ready for its checks")
    p.add_argument("epic"), p.add_argument("story")
    p = sub.add_parser("need", help="require an extra check")
    p.add_argument("epic"), p.add_argument("story"), p.add_argument("checks", nargs="+", choices=EXTRA_CHECKS)
    p = sub.add_parser("pass", help="record a passed check")
    p.add_argument("epic"), p.add_argument("story"), p.add_argument("check", choices=BASE_CHECKS + EXTRA_CHECKS)
    p.add_argument("--evidence", required=True)
    for name in ("fail", "block", "unblock"):
        p = sub.add_parser(name)
        p.add_argument("epic"), p.add_argument("story"), p.add_argument("--reason", required=True)
    args = parser.parse_args()

    if args.cmd == "lint":
        lint()
        return
    if args.cmd == "start":
        state = start(args)
        save(state)
        board(state)
        return
    state = load(args.epic)
    if args.cmd in ("board", "check"):
        finished = board(state)
        sys.exit(0 if finished or args.cmd == "board" else 1)
    if args.cmd == "merged":
        if not args.evidence.strip():
            sys.exit("Evidence cannot be empty")
        unready = [key for key, s in state["stories"].items() if s["blocked"] or waiting(s)]
        if unready:
            sys.exit(f"These stories have not passed their checks: {', '.join(unready)}")
        for s in state["stories"].values():
            s["merged"] = args.evidence
            log(s, "merged", args.evidence)
        save(state)
        board(state)
        return

    story = state["stories"].get(args.story)
    if story is None:
        sys.exit(f"{args.story} is not in {args.epic} ({state['release']})")
    if args.cmd == "need":
        story["required"] += [c for c in args.checks if c not in story["required"]]
    elif args.cmd in ("begin", "ready"):
        if story["blocked"]:
            sys.exit(f"{args.story} is blocked: {story['blocked']}")
        story["ready"] = args.cmd == "ready"
        log(story, args.cmd, "")
    elif args.cmd == "pass":
        if story["blocked"]:
            sys.exit(f"{args.story} is blocked: {story['blocked']}")
        if args.check not in story["required"]:
            sys.exit(f"{args.story} does not require {args.check}")
        if not args.evidence.strip():
            sys.exit("Evidence cannot be empty")
        if args.check != "qa" and "qa" not in story["passed"]:
            sys.exit("QA has to pass first")
        if args.check == "accept" and waiting(story):
            sys.exit(f"The team's checks come first: {', '.join(waiting(story))}")
        story["passed"][args.check] = args.evidence
        log(story, f"pass {args.check}", args.evidence)
    elif args.cmd == "fail":
        story["passed"], story["ready"], story["merged"] = {}, False, ""
        story["fails"] += 1
        log(story, "fail", args.reason)
        if story["fails"] >= MAX_FAILS:
            story["blocked"] = f"failed {story['fails']} times, needs the founder: {args.reason}"
    elif args.cmd == "block":
        story["blocked"] = args.reason
        log(story, "block", args.reason)
    elif args.cmd == "unblock":
        story["blocked"], story["fails"] = "", 0
        log(story, "unblock", args.reason)
    save(state)
    board(state)


if __name__ == "__main__":
    main()
