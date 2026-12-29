"""Run with: python3 -m unittest discover tests"""
import csv
import itertools
import json
import re
import subprocess
import sys
import tempfile
import unittest
import xml.dom.minidom
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
PLUGIN = REPO / "plugins" / "startup-kickoff"
sys.path.insert(0, str(PLUGIN / "scripts"))
import startup_kickoff as st  # noqa: E402


def config(**changes):
    cfg = json.loads(json.dumps(st.STARTER))
    cfg["project"].update(name="Tidy Clinic", pitch="Books visits", founder="Sam", domain="clinic scheduling", key="TIDY")
    for key, value in changes.items():
        if isinstance(value, dict):
            cfg[key].update(value)
        else:
            cfg[key] = value
    return cfg


def every_kind_of_project():
    surfaces = [["web"], ["mobile"], ["api"], ["cli"], ["mobile", "admin"], ["web", "mobile", "admin", "api"]]
    envs = [["production"], ["dev/test", "production"], ["dev", "staging", "production"]]
    techs = itertools.cycle(st.MOBILE)
    trackers = itertools.cycle(st.CHOICES["tracker"])
    for s, design, devops, data, extra, env in itertools.product(
            surfaces, st.CHOICES["design"], st.CHOICES["devops"], st.CHOICES["data"], [False, True], envs):
        if design != "none" and not {"web", "mobile", "admin"} & set(s):
            continue
        yield config(surfaces=s, environments=env, tracker=next(trackers), cloud="AWS" if extra else "",
                     mobile={"tech": next(techs) if "mobile" in s else ""}, project={"rtl": extra},
                     team={"design": design, "devops": devops, "data": data, "ai": extra, "monitoring": extra})


class Generator(unittest.TestCase):
    def test_every_combination_is_consistent(self):
        count = 0
        for raw in every_kind_of_project():
            count += 1
            cfg = st.check(raw)
            roles, files = st.make_files(cfg)
            absent = set(st.ROLES) - set(roles)
            for path, body in files.items():
                where = f"{path} for {raw['surfaces']} {raw['team']} {raw['environments']}"
                self.assertNotRegex(body, r"\{\{|\}\}", where)
                self.assertNotIn("None", body if not path.endswith(".py") else "", where)
                if path != "docs/team/TEAM.md":
                    for role in absent:
                        self.assertNotRegex(body, rf"\b{role}\b", f"{role} is not on the team: {where}")
                if path.startswith(".claude/"):
                    head = re.match(r"---\n(.*?)\n---\n\n", body, re.S)
                    self.assertTrue(head, where)
                    self.assertRegex(head[1], r"(?m)^name: [a-z-]+$")
                    self.assertRegex(head[1], r"(?m)^description: \S")
                numbers = [int(n) for n in re.findall(r"(?m)^(\d+)\. ", body)]
                for a, b in zip(numbers, numbers[1:]):
                    self.assertIn(b, (a + 1, 1), f"numbering in {where}")
            owners = {o for _, o, _ in st.owned_paths(cfg, roles)}
            self.assertLessEqual(owners, set(roles) | {"product-manager"})
            paths = [p for p, _, _ in st.owned_paths(cfg, roles)]
            self.assertEqual(len(paths), len(set(paths)))
            xml.dom.minidom.parseString(files["docs/team/team.svg"])
            compile(files["tools/epic.py"], "epic.py", "exec")
        self.assertGreater(count, 500)

    def test_core_team_is_small(self):
        roles, _ = st.make_files(st.check(config()))
        self.assertEqual(set(roles), {"architect", "backend-engineer", "web-developer", "qa-engineer", "domain-expert", "security-reviewer"})

    def test_awkward_names(self):
        cfg = config(project={"name": 'عيادة & <Co> "x"', "founder": "سارة"})
        _, files = st.make_files(st.check(cfg))
        xml.dom.minidom.parseString(files["docs/team/team.svg"])

    def test_field_with_punctuation_keeps_the_agent_readable(self):
        _, files = st.make_files(st.check(config(project={"domain": 'health: "triage" #1'})))
        line = re.search(r"(?m)^description: (.*)$", files[".claude/agents/domain-expert.md"])[1]
        self.assertIn('health: "triage" #1', json.loads(line))

    def test_mistakes_are_refused(self):
        bad = [
            config(surfaces=["website"]), config(surfaces=[]), config(surfaces=["mobile"]),
            config(environments=["dev"]), config(environments=["production", "production"]),
            config(tracker="trello"), config(project={"key": "a b"}), config(project={"name": " "}),
            config(team={"monitoring": "yes"}), config(team={"desing": "one"}),
            config(roles={"remove": ["qa-engineer"]}), config(roles={"remove": ["backend-engineer", "web-developer"]}),
            config(roles={"add": ["ux-designer"]}), config(roles={"add": ["mobile-developer"]}),
            config(surfaces=["cli"], team={"design": "one"}),
        ]
        for cfg in bad:
            with self.assertRaises(st.ConfigError, msg=json.dumps(cfg)):
                st.make_files(st.check(cfg))


def answers(names, source="founder"):
    return {n: {"value": "x", "from": source} for n in names}


class Interview(unittest.TestCase):
    everything = {**st.MAIN, **st.DETAIL}

    def make(self, mode, parameters, **changes):
        return st.make_files(st.check({**config(**changes), "interview": {"mode": mode}, "parameters": parameters}))

    def test_default_refuses_an_assumed_main_parameter(self):
        main = [n for n in st.MAIN if n not in st.PHONE_ONLY]
        self.make("default", {**answers(main), **answers(["scale"], "assumed")})
        self.make("default", answers(main, "delegated"))
        for name in main:
            for given in ({**answers(main), **answers([name], "assumed")}, answers(n for n in main if n != name)):
                with self.assertRaisesRegex(st.ConfigError, name):
                    self.make("default", given)

    def test_phone_app_adds_its_question(self):
        main = [n for n in st.MAIN if n not in st.PHONE_ONLY]
        with self.assertRaisesRegex(st.ConfigError, "mobile_tech"):
            self.make("default", answers(main), surfaces=["mobile"], mobile={"tech": "flutter"})

    def test_detailed_refuses_any_assumption(self):
        self.make("detailed", answers(self.everything))
        with self.assertRaisesRegex(st.ConfigError, "sign_in"):
            self.make("detailed", {**answers(self.everything), **answers(["sign_in"], "assumed")})

    def test_assume_takes_assumptions_and_lists_them(self):
        _, files = self.make("assume", answers(self.everything, "assumed"))
        self.assertEqual(files["docs/PARAMETERS.md"].count("Claude (assumed)"), len(self.everything))

    def test_mistakes_are_refused(self):
        for mode, given in [("quick", {}), ("", {"colour": {"value": "x", "from": "founder"}}), ("", {"cloud": "AWS"}), ("", [])]:
            with self.assertRaises(st.ConfigError):
                self.make(mode, given)

    def test_the_skill_describes_every_parameter(self):
        text = (PLUGIN / "skills/start/references/parameters.md").read_text(encoding="utf-8")
        self.assertEqual(set(re.findall(r"(?m)^\| `([a-z_]+)` \|", text)), set(self.everything))


class Files(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)

    def build(self, **changes):
        _, files = st.make_files(st.check(config(**changes)))
        return st.build(self.root, files)

    def test_hand_edits_survive_a_rebuild(self):
        self.build()
        mine = self.root / "CLAUDE.md"
        mine.write_text("mine", encoding="utf-8")
        for _ in range(2):
            _, pending = self.build(cloud="AWS")
            self.assertEqual(mine.read_text(encoding="utf-8"), "mine")
            self.assertEqual(pending, ["CLAUDE.md"])
        self.assertIn("AWS", (self.root / ".startup-kickoff/pending/CLAUDE.md").read_text(encoding="utf-8"))

    def test_existing_files_survive_the_first_build(self):
        (self.root / "CLAUDE.md").write_text("existing", encoding="utf-8")
        self.build()
        self.assertEqual((self.root / "CLAUDE.md").read_text(encoding="utf-8"), "existing")

    def test_windows_line_endings_are_not_an_edit(self):
        self.build()
        f = self.root / "CLAUDE.md"
        f.write_bytes(f.read_bytes().replace(b"\n", b"\r\n"))
        _, pending = self.build(cloud="AWS")
        self.assertEqual(pending, [])
        self.assertIn("AWS", f.read_text(encoding="utf-8"))

    def test_roles_can_join_and_leave(self):
        agent = self.root / ".claude/agents/devops-engineer.md"
        self.build(team={"devops": "one"})
        self.assertTrue(agent.exists())
        self.build()
        self.assertFalse(agent.exists())
        self.build(team={"devops": "one"})
        agent.write_text("tuned", encoding="utf-8")
        self.build()
        self.assertEqual(agent.read_text(encoding="utf-8"), "tuned")


class Tracker(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        _, files = st.make_files(st.check(config()))
        st.build(self.root, files)

    def backlog(self, *stories):
        cols = ["Issue Type", "Issue ID", "Summary", "Description", "Acceptance Criteria", "Priority", "Release", "Parent", "Labels"]
        rows = [["Epic", "E1", "Book", "", "", "High", "MVP", "", ""], *stories]
        with open(self.root / "docs/backlog.csv", "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows([cols, *rows])

    def run_it(self, *args):
        r = subprocess.run([sys.executable, str(self.root / "tools/epic.py"), *args], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def test_story_needs_every_check(self):
        self.backlog(["Story", "TIDY-1", "Pick", "", "Shows slots", "High", "MVP", "E1", ""])
        self.assertEqual(self.run_it("lint")[0], 0)
        self.assertEqual(self.run_it("start", "E1")[0], 0)
        self.assertEqual(self.run_it("need", "E1", "TIDY-1", "domain")[0], 0)
        self.assertNotEqual(self.run_it("need", "E1", "TIDY-1", "data")[0], 0, "this team has no analyst")
        self.assertEqual(self.run_it("need", "E1", "TIDY-1", "accept")[0], 0)
        self.assertNotEqual(self.run_it("pass", "E1", "TIDY-1", "review", "--evidence", "x")[0], 0, "QA comes first")
        for check in ("qa", "review"):
            self.run_it("pass", "E1", "TIDY-1", check, "--evidence", "x")
            self.assertEqual(self.run_it("check", "E1")[0], 1)
        self.assertNotEqual(self.run_it("pass", "E1", "TIDY-1", "accept", "--evidence", "x")[0], 0, "the checks come first")
        self.assertNotEqual(self.run_it("merged", "E1", "--evidence", "x")[0], 0, "the checks come first")
        self.run_it("pass", "E1", "TIDY-1", "domain", "--evidence", "x")
        self.assertEqual(self.run_it("check", "E1")[0], 0)

    def test_done_needs_the_merge_and_the_founder(self):
        self.backlog(*(["Story", f"TIDY-{n}", "Pick", "", "Shows slots", "High", "MVP", "E1", ""] for n in (1, 2)))
        self.run_it("start", "E1")
        self.run_it("need", "E1", "TIDY-1", "accept")

        def states():
            return re.findall(r"TIDY-\d +(to do|in progress|in review|waiting for you|blocked|done) ", self.run_it("board", "E1")[1])
        self.assertEqual(states(), ["to do", "to do"])
        self.run_it("begin", "E1", "TIDY-1")
        self.run_it("begin", "E1", "TIDY-2")
        self.run_it("ready", "E1", "TIDY-2")
        self.assertEqual(states(), ["in progress", "in review"])
        for story in ("TIDY-1", "TIDY-2"):
            for check in ("qa", "review"):
                self.run_it("pass", "E1", story, check, "--evidence", "x")
        self.assertEqual(states(), ["waiting for you", "in review"])
        self.assertEqual(self.run_it("merged", "E1", "--evidence", "pull request 1")[0], 0)
        self.assertEqual(states(), ["waiting for you", "done"])
        self.run_it("pass", "E1", "TIDY-1", "accept", "--evidence", "Sam said yes")
        self.assertEqual(states(), ["done", "done"])
        self.run_it("fail", "E1", "TIDY-1", "--reason", "wrong day")
        self.assertEqual(states(), ["in progress", "done"])

    def sprint(self, day, *args):
        """Runs tools/sprint.py as if today were that day."""
        code = "import sys, datetime; sys.path.insert(0, sys.argv[1]); import sprint; sprint.main(sys.argv[3:], datetime.date.fromisoformat(sys.argv[2]))"
        r = subprocess.run([sys.executable, "-c", code, str(self.root / "tools"), day, *args], capture_output=True, text=True, encoding="utf-8")
        return r.returncode, r.stdout + r.stderr

    def read(self, name):
        return (self.root / "docs/sprints" / name).read_text(encoding="utf-8")

    def test_a_whole_sprint(self):
        self.backlog(*(["Story", f"TIDY-{n}", f"Pick | {n}", "", "Shows slots", "High", "MVP", "E1", ""] for n in range(1, 5)))
        self.assertNotEqual(self.sprint("2030-01-07", "update")[0], 0, "nothing planned yet")
        self.assertNotEqual(self.sprint("2030-01-07", "plan", "TIDY-9")[0], 0, "not in the backlog")
        self.assertEqual(self.sprint("2030-01-07", "plan", "TIDY-1", "TIDY-2", "TIDY-3", "--goal", "Book a visit")[0], 0)
        self.assertIn("Sprint 1, 2030-01-07 to 2030-01-13: 7 days left", self.read("PROGRESS.md"))
        self.assertNotEqual(self.sprint("2030-01-08", "plan", "TIDY-4")[0], 0, "sprint 1 is open")
        self.run_it("start", "E1")
        self.run_it("need", "E1", "TIDY-2", "accept")
        for story in ("TIDY-1", "TIDY-2", "TIDY-4"):
            for check in ("qa", "review"):
                self.run_it("pass", "E1", story, check, "--evidence", "12 tests passed")
        self.run_it("block", "E1", "TIDY-3", "--reason", "needs the price list from Sam")
        self.sprint("2030-01-09", "drop", "TIDY-3", "--reason", "later")
        self.sprint("2030-01-09", "add", "TIDY-3", "--reason", "back again")
        self.sprint("2030-01-09", "note", "decision", "Prices stay hidden")
        page = self.read("PROGRESS.md")
        waiting, held = page.split("## Waiting for you")[1].split("## Held up")
        self.assertIn("TIDY-2", waiting)
        self.assertIn("needs the price list from Sam", held.split("## Stories")[0])
        self.assertIn("0 of 3 done", page)
        self.run_it("unblock", "E1", "TIDY-3", "--reason", "got it")
        for check in ("qa", "review"):
            self.run_it("pass", "E1", "TIDY-3", check, "--evidence", "x")
        self.sprint("2030-01-12", "update")
        self.assertIn("Merge its pull request", self.read("PROGRESS.md"))
        self.run_it("merged", "E1", "--evidence", "pull request 1")
        code, out = self.sprint("2030-01-13", "close")
        self.assertIn("next sprint: TIDY-2", out)
        report = self.read("sprint-1.md")
        for words in ("2 of 3 planned stories are done", "Prices stay hidden", "added TIDY-3. back again", "Book a visit"):
            self.assertIn(words, report)
        self.assertIn("3 of 4 done", self.read("PROGRESS.md"), "the release counts every story")
        self.run_it("pass", "E1", "TIDY-2", "accept", "--evidence", "Sam said yes")
        self.sprint("2030-01-14", "update")
        self.assertEqual(self.read("sprint-1.md"), report, "a closed sprint keeps its result")
        self.assertNotEqual(self.sprint("2030-01-14", "note", "good", "x")[0], 0)
        self.assertNotEqual(self.sprint("2030-01-14", "plan", "TIDY-2")[0], 0, "already done")

    def test_sprint_length_is_a_setting(self):
        def built(**changes):
            return st.make_files(st.check(config(**changes)))[1]
        self.assertIn("DAYS = 14\n", built(sprint={"days": 14})["tools/sprint.py"])
        none = built(sprint={"days": 0})
        self.assertFalse([p for p in none if "sprint" in p])
        for path, text in none.items():
            self.assertNotIn("sprint", text.lower() if path != "docs/PARAMETERS.md" else "", path)
        with self.assertRaises(st.ConfigError):
            built(sprint={"days": 5})

    def test_lint_finds_mistakes(self):
        self.backlog(["Story", "TIDY-1", "Pick", "", "", "High", "MVP", "E9", ""], ["Story", "TIDY-1", "", "", "x", "High", "", "E1", ""])
        code, out = self.run_it("lint")
        self.assertEqual(code, 1)
        for words in ("not an epic", "no acceptance criteria", "used twice", "no release", "no summary"):
            self.assertIn(words, out)

    def test_backlog_example_in_the_docs_is_valid(self):
        text = (PLUGIN / "skills/prd/references/backlog-format.md").read_text(encoding="utf-8")
        example = re.search(r"```csv\n(.*?)```", text, re.S)[1]
        (self.root / "docs/backlog.csv").write_text(example, encoding="utf-8")
        self.assertEqual(self.run_it("lint")[0], 0)


class Examples(unittest.TestCase):
    def test_examples_are_up_to_date(self):
        folders = [p.parent for p in (REPO / "examples").glob("*/config.json")]
        self.assertTrue(folders)
        for folder in folders:
            _, files = st.make_files(st.check(json.loads((folder / "config.json").read_text(encoding="utf-8"))))
            for name in ("TEAM.md", "team.svg"):
                self.assertEqual((folder / name).read_text(encoding="utf-8"), files[f"docs/team/{name}"], "run python3 examples/refresh.py")


class DirectoryEdition(unittest.TestCase):
    """Anthropic's directory takes only instructions and pictures from a publisher that is not verified."""

    @classmethod
    def setUpClass(cls):
        sys.path.insert(0, str(REPO / "tools"))
        import build_directory_edition as edition
        cls.files, cls.out = edition.edition(), edition.OUT
        cls.texts = {p: c.decode("utf-8") for p, c in cls.files.items() if not p.endswith(".png")}
        cls.guide = cls.texts["skills/team/references/build.md"]

    def test_is_up_to_date(self):
        on_disk = {p.relative_to(self.out).as_posix(): p for p in self.out.rglob("*") if p.is_file()}
        self.assertEqual(set(on_disk), set(self.files), "run python3 tools/build_directory_edition.py")
        for path, content in self.files.items():
            self.assertEqual(on_disk[path].read_bytes().replace(b"\r\n", b"\n") if path in self.texts else on_disk[path].read_bytes(), content, path)

    def test_holds_no_script(self):
        for path, text in self.texts.items():
            self.assertRegex(path, r"(\.md|/plugin\.json|^LICENSE)$")
            self.assertNotRegex(path.lower(), r"(^|/)(claude|claude\.local|agents)\.md$|(^|/)(commands|agents|scripts|hooks)/")
            self.assertFalse(text.startswith("#!"), path)
            self.assertNotRegex(text, r"(?i)\bmcp\b|mcp\.", f"{path} must not have people add a server")
            self.assertNotRegex(text, r"(?i)jira|confluence|atlassian|`tracker`|\bconnector", f"{path} must not send work to another service")
            self.assertNotRegex(text, r"\.py\b|\bpython|\bpy -3|CLAUDE_PLUGIN_ROOT|\[\[|!`|gh auth", path)
        self.assertLess(sum(map(len, self.texts.values())), 500 * 1024)

    def test_links_reach_a_file(self):
        for path, text in self.texts.items():
            for link in re.findall(r"\]\(([^)#:]+)\)", text):
                target = (self.out / path).parent / link
                self.assertTrue(target.exists(), f"{path} links to {link}")

    def test_guide_covers_what_the_templates_use(self):
        names, values = set(), set()
        for path, text in self.texts.items():
            if path.startswith("skills/team/references/") and not path.endswith("build.md"):
                for tag in re.findall(r"\{\{([^{}]+)\}\}", text):
                    if tag.startswith("#if "):
                        names |= {n.strip().lstrip("!") for n in tag[4:].split("|")}
                    elif tag not in ("else", "/if") and not tag.startswith("paths:"):
                        values.add(tag)
        for name in (names - set(st.ROLES) - set(st.CHOICES["surfaces"])) | values:
            self.assertIn(f"`{name}`", self.guide)

    def test_guide_has_every_owned_path(self):
        for raw in every_kind_of_project():
            cfg = st.check(raw)
            for path, _, purpose in st.owned_paths(cfg, st.pick_roles(cfg)):
                self.assertRegex(self.guide, rf"\| `{re.escape(path)}` \| [^|]+ \| {re.escape(purpose)} \|")


if __name__ == "__main__":
    unittest.main()
