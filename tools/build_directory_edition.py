#!/usr/bin/env python3
"""Builds directory/startup-kickoff, the edition for Anthropic's plugin directory.

The directory takes scripts only from verified organizations. This edition has none:
Claude fills in the same templates by following skills/team/references/build.md.
It also leaves out what the directory's automatic review may refuse: the workspace skill,
which sends a project to Jira, Confluence or GitHub, and setting up a daily schedule.
Run it after any change to the plugin. The tests fail when the result is out of date.
"""
import json
import re
import shutil
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
FULL = REPO / "plugins" / "startup-kickoff"
OUT = REPO / "directory" / "startup-kickoff"
TEXTS = Path(__file__).resolve().parent / "directory"
sys.path.insert(0, str(FULL / "scripts"))
import startup_kickoff as st  # noqa: E402

BUILD = "[the build guide](../team/references/build.md)"

# Each text on the left has to be there exactly once, so a change to the plugin cannot slip past this list.
CHANGES = {
    "skills/start/SKILL.md": [
        ('The generator is `"${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py"`. It needs Python 3.9 or later: try `python3`, then `python`, then `py -3`.\n\n', ""),
        ("1. Run it with `init . --mode MODE`. Fill in `.startup-kickoff/config.json`, including `parameters`, then run it with `plan .`. It refuses a config where a parameter this mode has to ask about is missing or marked `assumed`. If that happens, go back and ask the founder. Never relabel an assumption to get past it.",
         f"1. Write `.startup-kickoff/config.json` as part 1 of {BUILD} describes, with the mode in `interview.mode` and every answer in `parameters`. If a parameter this mode has to ask about is missing or marked `assumed`, go back and ask the founder. Never relabel an assumption to get past it."),
        ("`docs/team/` with a picture", "`docs/team/` with a diagram"),
        ("about 12 questions in three rounds", "about 10 questions in three rounds"),
        ("| Workspace | `startup-kickoff:workspace` | Jira and Confluence, or GitHub Issues. Skip it when the tracker is files only |\n", ""),
        ("No mode covers creating anything outside this folder. Jira, Confluence and GitHub always need the founder's yes to the plan, and assume mode uses files only.",
         "No mode covers creating anything outside this folder."),
        ("offer to run `git init` and make the first commit. Create or push a remote repository only if the founder asks, and ask whether it is public or private.",
         "suggest that the founder makes it one, so that every change can be undone."),
        ("and the backlog passes `tools/epic.py lint`", "and the backlog follows its format: every story has its own ID, an epic, a release and criteria"),
    ],
    "skills/team/SKILL.md": [
        ("with a picture of the structure", "with a diagram of the structure"),
        ('The generator is `"${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py"`. It needs Python 3.9 or later. Try `python3`, then `python`, then `py -3`. If none works, tell the founder how to install Python and stop; do not write the files by hand.\n',
         "Read [the build guide](references/build.md) and follow it part by part. It has the config, the rules for picking roles, the templates and the final check.\n"),
        ('1. For a new team without a config run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py" init .`, which writes `.startup-kickoff/config.json` and prints the allowed values. Fill it in from the answers.',
         "1. For a new team without a config, write `.startup-kickoff/config.json` from the answers."),
        ("2. Run it with `plan .` and show the founder the team:", "2. Work out the roles and show the founder the team:"),
        ("Leave `tracker`, `cloud`, `interview` and `parameters` as they are;", "Leave `cloud`, `interview` and `parameters` as they are;"),
        ("3. Run it with `build .`.\n4. Look at `docs/team/team.svg` and link the founder to `docs/team/TEAM.md`.",
         "3. Write the files, then do every check in the last part of the guide.\n4. Link the founder to `docs/team/TEAM.md`."),
        ("The generator never overwrites a file the founder edited. It puts the new version in `.startup-kickoff/pending/`. If that happens, show the differences and merge what the founder wants, then delete that folder.",
         "Never replace a file that already exists without showing the founder the difference and getting a yes."),
    ],
    "skills/prd/SKILL.md": [
        ("4. If `tools/epic.py` exists, run it with `lint` and fix what it reports. If the team is not set up yet, the `start` skill checks this at the end.",
         "4. Read the backlog again and fix any story without its own ID, a parent that is one of the epics, a release or criteria, and any epic without stories."),
    ],
    "skills/prd/references/backlog-format.md": [
        ("It can be imported into Jira, and `tools/epic.py` reads it.", "The product manager works from it."),
        (" Write the file with a CSV library, not by joining text.", " Double any quote inside a quoted field."),
    ],
    "skills/architecture/SKILL.md": [
        ('and run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py" build .` so the team\'s files use it. Use `python` or `py -3` if `python3` is missing.',
         "and update the cloud in `CLAUDE.md` and in the files under `.claude/agents/` that name it."),
    ],
    "skills/start/references/parameters.md": [
        ("The settings that the generator uses go in their own fields too: `surfaces`, `mobile`, `team`, `environments`, `tracker`, `sprint`, `cloud`.",
         "These settings go in their own fields too: `surfaces`, `mobile`, `team`, `environments`, `sprint`, `cloud`."),
        ("| `tracker` | Where should the work be tracked? | Files only; GitHub Issues; Jira; Jira and Confluence | Files only |\n", ""),
    ],
    "templates/CLAUDE.md": [
        ("- `epics/<ID>.json` is the live state of an epic. Change it only with `tools/epic.py` (`python3`, or `python` on Windows).",
         "- `epics/<ID>.md` is the live state of an epic. Only the product manager changes it."),
    ],
    "templates/skills/monitor-production/SKILL.md": [("Use on the daily schedule or when asked", "Use when asked")],
    "templates/skills/run-epic/SKILL.md": [("`epics/<ID>.json`", "`epics/<ID>.md`")],
    "templates/agents/product-manager.md": [
        ("The tracker is `python3 tools/epic.py`. On Windows, use `python` if `python3` is missing.",
         "The tracker is `epics/<ID>.md`, which you keep up to date yourself. It has one table with a row for each story and the columns Story, Summary, Needs, Passed, Fails and Status, and below it a log with the date, the story, the result and the evidence or reason. Status is to do, in progress, in review, waiting for you, blocked or done."),
        ("Run `epic.py lint` and fix what it finds.", "Fix any story without its own ID, an epic, a release or criteria."),
        ("run `epic.py start <ID> --release <release>`", "write `epics/<ID>.md` with every story of that release"),
        ("Run `python3 tools/sprint.py update` whenever a status changes, and save each decision of the founder with `sprint.py note decision`.",
         "Update that page whenever a status changes, and write each decision of the founder in the sprint's report."),
        ("Run `epic.py begin <story>`. **qa-engineer**", "Mark the story in progress. **qa-engineer**"),
        ("run `epic.py ready <story>`", "mark the story in review"),
        ("run `epic.py merged <ID> --evidence <link>`", "write the link in the log"),
        ("Flag the extra checks with `epic.py need`.", "Write them in its Needs column, with any extra check it calls for."),
        ("Record `pass <story> qa` or `fail`.", "Record `qa` or a fail. No other check counts before `qa` has passed."),
        ("Any `fail` clears earlier passes, so the story goes through the checks again.", "Any fail empties the Passed column and adds one to Fails, so the story goes through the checks again."),
        ("After three failures the tracker blocks the story: stop guessing,", "After three failures mark the story blocked: stop guessing,"),
        ("Keep going until `epic.py check <ID>` exits 0.", "Keep going until every story in `epics/<ID>.md` has passed every check it needs except `accept`, each with evidence in the log. Read the file again to confirm it; do not go by memory."),
        ("to make the check pass", "to finish sooner"),
        ("ask the founder for a daily time, then schedule the `monitor-production` skill.", "tell the founder that running `/monitor-production` once a day gives them the report."),
    ],
}

MOVES = {
    "templates/CLAUDE.md": "skills/team/references/project-rules.md",
    "templates/skills/run-epic/SKILL.md": "skills/team/references/run-epic.md",
    "templates/skills/monitor-production/SKILL.md": "skills/team/references/monitor-production.md",
}


def changed(path):
    text = (FULL / path).read_text(encoding="utf-8")
    for old, new in CHANGES.get(path, []):
        if text.count(old) != 1:
            raise SystemExit(f"{path}: expected this text once, update CHANGES: {old[:80]}")
        text = text.replace(old, new)
    # Work is tracked in files only, so the parts about an outside tracker never apply.
    return re.sub(r"\{\{#if (?:jira|confluence|github|jira\|github)\}\}\n?.*?\{\{/if\}\}\n?", "", text, flags=re.S)


def guide():
    roles = [f"| {name}: {title} | {group} | {does} | {why[0].upper() + why[1:]} | {st.LATER.get(name, 'core role')} |"
             for name, (title, group, does, why) in st.ROLES.items()]
    lists = {
        "starter": json.dumps({k: v for k, v in st.STARTER.items() if k != "tracker"}, indent=2),
        "choices": "\n".join(f"- {name}: {', '.join(f'`{v}`' for v in values)}" for name, values in st.CHOICES.items() if name != "tracker"),
        "main": ", ".join(f"`{n}`" for n in st.MAIN if n != "tracker"),
        "detail": ", ".join(f"`{n}`" for n in st.DETAIL),
        "builders": ", ".join(st.BUILDERS),
        "mobile": "\n".join(f"| `{key}` | {' | '.join(row)} |" for key, row in st.MOBILE.items()),
        "roles": "\n".join(roles),
    }
    text = (TEXTS / "build.md").read_text(encoding="utf-8")
    for name, value in lists.items():
        text = text.replace(f"[[{name}]]", value)
    return text


def edition():
    """Every file of the edition as path: bytes."""
    files = {}
    for source in sorted([*FULL.glob("skills/**/*.md"), *FULL.glob("templates/**/*.md")]):
        path = source.relative_to(FULL).as_posix()
        if path.startswith(("skills/workspace/", "templates/skills/sprint/")):
            continue
        target = MOVES.get(path, path.replace("templates/agents/", "skills/team/references/roles/"))
        files[target] = changed(path).encode()
    files["skills/team/references/build.md"] = guide().encode()
    files["skills/team/references/sprint.md"] = (TEXTS / "sprint.md").read_text(encoding="utf-8").encode()
    files["README.md"] = (TEXTS / "README.md").read_text(encoding="utf-8").encode()
    files["LICENSE"] = (REPO / "LICENSE").read_text(encoding="utf-8").encode()
    manifest = json.loads((FULL / ".claude-plugin/plugin.json").read_text(encoding="utf-8"))
    manifest["keywords"].remove("jira")
    files[".claude-plugin/plugin.json"] = (json.dumps(manifest, indent=2, ensure_ascii=False) + "\n").encode()
    files[".claude-plugin/icon.png"] = (FULL / ".claude-plugin/icon.png").read_bytes()
    return files


if __name__ == "__main__":
    shutil.rmtree(OUT, ignore_errors=True)
    for path, content in edition().items():
        (OUT / path).parent.mkdir(parents=True, exist_ok=True)
        (OUT / path).write_bytes(content)
    print(f"Built {OUT.relative_to(REPO)}")
