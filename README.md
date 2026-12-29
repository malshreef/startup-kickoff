# Startup Kickoff

[![Test](https://github.com/malshreef/startup-kickoff/actions/workflows/test.yml/badge.svg)](https://github.com/malshreef/startup-kickoff/actions/workflows/test.yml) [![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Claude Code plugin that takes you from an idea to a project an agent team can build. It interviews you, then writes:

1. **A PRD and backlog:** the smallest useful version, with stories that have testable acceptance criteria.
2. **An agent team:** only the roles your project needs, with a picture of the structure and a page explaining each role.
3. **A draft architecture:** cloud, shape, diagram, cost range and the assumptions to check. You detail it later.
4. **Weekly sprints you can follow:** one page with what is done, held up and waiting for you, and a short report when each sprint ends.
5. **A workspace, if you want one:** Jira and Confluence, Jira alone, GitHub Issues, or just files.

![Example team for a phone app marketplace: a founder, a product manager and 15 specialists](examples/mobile-marketplace/team.svg)

## Install

You need [Claude Code](https://code.claude.com/docs) and Python 3.9 or later.

```bash
claude plugin marketplace add malshreef/startup-kickoff
claude plugin install startup-kickoff@startup-kickoff
```

Downloading or unzipping the files does not install the plugin; these commands do. From a local copy, replace the first command with `claude plugin marketplace add ./startup-kickoff`. Check with `claude plugin list`, then start a new session.

## Use

Open Claude Code in an empty folder and run:

```
/startup-kickoff:start an app that lets neighbours lend and borrow tools
```

It interviews you, shows a summary of every choice, and creates the project after you approve. There are three modes:

| Command | Mode |
| --- | --- |
| `/startup-kickoff:start <idea>` | **Default:** about 12 questions on the main choices, such as customers, team size, phone app technology, hosting, environments and budget |
| `/startup-kickoff:start detailed <idea>` | **Detailed:** about 30 questions covering every parameter |
| `/startup-kickoff:start assume <idea>` | **Assume:** no interview. It picks the most sensible value for each parameter and goes ahead |

`docs/PARAMETERS.md` lists every choice and whether you or Claude made it. When it finishes, open a new session in the folder and start building with `/run-epic E1 MVP`.

Each step also works alone:

| Command | What it does |
| --- | --- |
| `/startup-kickoff:prd` | Writes or updates `docs/PRD.md` and `docs/backlog.csv` |
| `/startup-kickoff:team` | Sets up the team, or adds and removes roles later |
| `/startup-kickoff:architecture` | Writes draft 0; run it again with `detail` to settle the open decisions |
| `/startup-kickoff:workspace` | Sets up Jira, Confluence or GitHub Issues from the backlog |

## The team

Every project starts with a small core. Your answers add the rest.

| Group | Roles | Joins when |
| --- | --- | --- |
| Core | Product manager, architect, backend engineer, QA engineer, domain expert, security reviewer | Always |
| Screens | Web developer, mobile developer (Flutter, React Native, native, or Kotlin Multiplatform) | You have a web interface or a phone app |
| Design | One product designer, or a UX and a UI designer | Customers see screens |
| Data | Product analyst, data engineer | Decisions rest on usage, or data is part of the product |
| DevOps | DevOps, release and reliability engineers | You have more than one environment, app stores or paying customers |
| AI | AI engineer | A feature depends on a model's answers |
| After go-live | Production monitor | You want a daily report of bugs and ideas |

See the generated page for [a small web app](examples/small-web-app/TEAM.md) and [a phone app marketplace](examples/mobile-marketplace/TEAM.md).

**How the team works.** You are the founder. The product manager is your main session: it takes one epic at a time and directs the specialists. QA writes the tests before the code exists, and whoever builds a story never approves it. Merging and releasing stay your decision.

**How you follow it.** Run `/sprint plan` to choose the week's stories, `/sprint` to see where they stand, and `/sprint close` for the report. A story is done only when its checks passed with evidence, its code is merged and you accepted it, if it is something you can see or try. "Nearly there" stays in review. Choose two-week sprints or none if you prefer.

A larger team uses more of your Claude usage on each story, so start small and add roles when `docs/team/TEAM.md` says it is time.

## Good to know

- Your answers are saved in `.startup-kickoff/config.json`. Commit it, so you can change the team later.
- Files you edit by hand are never overwritten. New versions go to `.startup-kickoff/pending/` for you to merge.
- The plugin asks before it creates anything in Jira, Confluence or GitHub. It never creates accounts, buys anything or deploys.
- `directory/` holds a second edition without scripts, for Claude's plugin directory. It asks the same questions; Claude writes the team files itself, draws the team as a diagram in the page, and tracks work in files only, without Jira, Confluence or GitHub Issues. Install only one of the two.
- The interview is in your language. The generated team files are in English.

## Develop

```bash
python3 -m unittest discover tests        # over 500 kinds of project
python3 examples/refresh.py               # after changing a template
python3 tools/build_directory_edition.py  # after any change to the plugin
claude plugin validate --strict plugins/startup-kickoff
claude --plugin-dir plugins/startup-kickoff  # try it without installing
```

If it saved you a day of setup, a star helps other people find it. Found a question it should ask, or a role that is missing? [Open an issue](https://github.com/malshreef/startup-kickoff/issues).

See [CONTRIBUTING.md](CONTRIBUTING.md). Licensed under [MIT](LICENSE).
