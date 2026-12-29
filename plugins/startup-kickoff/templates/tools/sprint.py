#!/usr/bin/env python3
"""Plans one-week sprints and writes the progress page and the sprint reports.

The status of every story comes from epics/, so a page can never say more than the tracker.
"""
import argparse
import json
import sys
from datetime import date, timedelta

import epic as tracker

DAYS = 7
FOLDER = tracker.ROOT / "docs" / "sprints"
NOTES = {
    "decision": "What the founder decided",
    "good": "What went well",
    "slow": "What slowed us down",
    "change": "What we change next",
}
ORDER = ["waiting for you", "blocked", "in review", "in progress", "to do", "done"]


def load():
    path = FOLDER / "sprints.json"
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []


def write(name, text):
    FOLDER.mkdir(parents=True, exist_ok=True)
    (FOLDER / name).write_text(text, encoding="utf-8")


def stories():
    """Every story in the backlog, with its live status from the epics that have started."""
    out = {}
    for row in tracker.read_backlog():
        if row["Issue Type"] == "Story":
            out[row["Issue ID"]] = {"summary": row["Summary"], "release": row["Release"], "status": "to do", "detail": "", "proof": ""}
    for path in sorted((tracker.ROOT / "epics").glob("*.json")):
        for key, story in json.loads(path.read_text(encoding="utf-8"))["stories"].items():
            if key not in out:
                continue
            state = tracker.status(story)
            left = tracker.waiting(story)
            detail = story["blocked"]
            if state == "waiting for you":
                detail = "Try it, then accept it or say what is wrong"
            elif state == "in review":
                detail = f"Checks left: {', '.join(left)}" if left else "Checks passed, not merged yet"
            out[key].update(status=state, detail=detail, proof=story["passed"].get("qa", ""))
    return out


def to_merge():
    """Epics whose stories have all passed, so the founder can merge them."""
    out = []
    for path in sorted((tracker.ROOT / "epics").glob("*.json")):
        found = json.loads(path.read_text(encoding="utf-8"))["stories"].values()
        if all(not s["blocked"] and not tracker.waiting(s) for s in found) and not all(s.get("merged") for s in found):
            out.append(f"- **{path.stem}**: every story passed its checks. Merge its pull request")
    return out


def snapshot(sprint, live):
    """A closed sprint keeps the statuses it ended with."""
    if sprint.get("closed"):
        return sprint["closed"]
    gone = {"summary": "No longer in the backlog", "status": "to do", "detail": "", "proof": "", "release": ""}
    return {key: live.get(key, gone) for key in sprint["stories"]}


def bar(done, total):
    filled = round(20 * done / total) if total else 0
    return f"`{'█' * filled}{'░' * (20 - filled)}` {done} of {total} done"


def cell(text):
    return " ".join(text.split()).replace("|", "/")


def table(rows):
    out = ["| Story | What it is | Status | Waiting for | Proof |", "| --- | --- | --- | --- | --- |"]
    for key, s in sorted(rows.items(), key=lambda item: ORDER.index(item[1]["status"])):
        out.append(f"| {key} | {cell(s['summary'])} | {s['status'].capitalize()} | {cell(s['detail'])} | {cell(s['proof'])} |")
    return out


def listed(rows, status):
    return [f"- **{key}** {cell(s['summary'])}: {cell(s['detail'])}" for key, s in rows.items() if s["status"] == status]


def period(sprint):
    return f"{sprint['start']} to {sprint['end']}"


def page(sprint, live, release, today):
    rows = snapshot(sprint, live)
    done = sum(s["status"] == "done" for s in rows.values())
    whole = [s for s in live.values() if tracker.in_release(s["release"], release)]
    left = (date.fromisoformat(sprint["end"]) - today).days + 1
    when = "closed" if sprint.get("closed") else f"{left} days left, counting today" if left > 1 else "last day" if left == 1 else "over, waiting for its report"
    out = ["# Sprint progress", "", f"Sprint {sprint['number']}, {period(sprint)}: {when}. Updated {today}.", ""]
    if sprint["goal"]:
        out += [f"**Goal:** {sprint['goal']}", ""]
    out += [f"- Sprint {sprint['number']}: {bar(done, len(rows))}",
            f"- {release}: {bar(sum(s['status'] == 'done' for s in whole), len(whole))}", "",
            "## Waiting for you", "", *((listed(rows, "waiting for you") + to_merge()) or ["Nothing."]), "",
            "## Held up", "", *(listed(rows, "blocked") or ["Nothing."]), "",
            "## Stories in this sprint", "", *table(rows), "",
            "Done means that the checks passed, the code is merged and, for anything you can see or try, you accepted it.", "",
            "_Written by `tools/sprint.py`. Edits made here are lost._", ""]
    return "\n".join(out)


def report(sprint, live):
    rows = snapshot(sprint, live)
    done = {k: s for k, s in rows.items() if s["status"] == "done"}
    rest = {k: s for k, s in rows.items() if s["status"] != "done"}
    out = [f"# Sprint {sprint['number']} report" + ("" if sprint.get("closed") else " (draft)"), "",
           f"{period(sprint)}. {len(done)} of {len(rows)} planned stories are done.", ""]
    if sprint["goal"]:
        out += [f"**Goal:** {sprint['goal']}", ""]
    out += ["## Done", "", *(table(done) if done else ["Nothing yet."]), "",
            "## Not done", "", *(table(rest) if rest else ["Nothing. The whole plan is done."]), ""]
    if sprint["changes"]:
        out += ["## Changes to the plan", "", *(f"- {c}" for c in sprint["changes"]), ""]
    for kind, title in NOTES.items():
        out += [f"## {title}", "", *([f"- {n}" for n in sprint["notes"][kind]] or ["Nothing noted."]), ""]
    out += ["_Written by `tools/sprint.py`. Edits made here are lost._", ""]
    return "\n".join(out)


def known(keys, live):
    missing = [k for k in keys if k not in live]
    if missing:
        sys.exit(f"Not in docs/backlog.csv: {', '.join(missing)}")


def plan(sprints, args, live, today):
    if sprints and not sprints[-1].get("closed"):
        sys.exit(f"Sprint {sprints[-1]['number']} is still open; close it first")
    known(args.stories, live)
    finished = [k for k in args.stories if live[k]["status"] == "done"]
    if finished:
        sys.exit(f"Already done: {', '.join(finished)}")
    after = date.fromisoformat(sprints[-1]["end"]) + timedelta(days=1) if sprints else today
    start = args.start or max(after, today)
    if sprints and start < after:
        sys.exit(f"Sprint {sprints[-1]['number']} ends on {sprints[-1]['end']}; start later")
    sprints.append({
        "number": len(sprints) + 1, "start": str(start), "end": str(start + timedelta(days=DAYS - 1)), "goal": args.goal,
        "stories": list(dict.fromkeys(args.stories)), "changes": [], "notes": {kind: [] for kind in NOTES},
    })


def main(argv=None, today=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    today = today or date.today()
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--release", default="MVP", help="the release shown in the second progress bar")
    sub = parser.add_subparsers(dest="cmd", required=True)
    p = sub.add_parser("plan", help="start the next sprint with these stories")
    p.add_argument("stories", nargs="+"), p.add_argument("--goal", default=""), p.add_argument("--start", type=date.fromisoformat, help="YYYY-MM-DD")
    for name in ("add", "drop"):
        p = sub.add_parser(name, help=f"{name} a story during the sprint")
        p.add_argument("story"), p.add_argument("--reason", required=True)
    p = sub.add_parser("note", help="keep something for the report")
    p.add_argument("kind", choices=NOTES), p.add_argument("text")
    sub.add_parser("update", help="write the progress page and the draft report again")
    sub.add_parser("close", help="end the sprint, keep its statuses and write the final report")
    args = parser.parse_args(argv)

    sprints, live = load(), stories()
    if args.cmd == "plan":
        plan(sprints, args, live, today)
    elif not sprints:
        sys.exit("No sprint has been planned yet")
    sprint = sprints[-1]
    if args.cmd in ("add", "drop", "note", "close") and sprint.get("closed"):
        sys.exit(f"Sprint {sprint['number']} is closed; plan the next one")
    if args.cmd == "add":
        known([args.story], live)
        if args.story in sprint["stories"]:
            sys.exit(f"{args.story} is already in sprint {sprint['number']}")
        sprint["stories"].append(args.story)
        sprint["changes"].append(f"{today}: added {args.story}. {args.reason}")
    elif args.cmd == "drop":
        if args.story not in sprint["stories"]:
            sys.exit(f"{args.story} is not in sprint {sprint['number']}")
        sprint["stories"].remove(args.story)
        sprint["changes"].append(f"{today}: dropped {args.story}. {args.reason}")
    elif args.cmd == "note":
        sprint["notes"][args.kind].append(" ".join(args.text.split()))
    elif args.cmd == "close":
        sprint["closed"] = snapshot(sprint, live)
    write("sprints.json", json.dumps(sprints, ensure_ascii=False, indent=2) + "\n")
    write("PROGRESS.md", page(sprint, live, args.release, today))
    write(f"sprint-{sprint['number']}.md", report(sprint, live))
    print(f"Wrote docs/sprints/PROGRESS.md and docs/sprints/sprint-{sprint['number']}.md")
    if args.cmd == "close":
        carried = [k for k, s in sprint["closed"].items() if s["status"] != "done"]
        print(f"Not done, so candidates for the next sprint: {', '.join(carried) or 'none'}")


if __name__ == "__main__":
    main()
