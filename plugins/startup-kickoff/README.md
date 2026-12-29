# Startup Kickoff

Takes you from an idea to a project folder an agent team can build. It interviews you about the product, the team and the platform, shows a summary for your approval, then writes a first PRD and backlog, an agent team with only the roles your project needs, and a draft architecture.

## Use

| Command | What it does |
| --- | --- |
| `/startup-kickoff:start <idea>` | Asks about 12 main questions, then creates the project |
| `/startup-kickoff:start detailed <idea>` | Asks about every parameter, around 30 questions |
| `/startup-kickoff:start assume <idea>` | Asks nothing and lists what it assumed |
| `/startup-kickoff:prd` | Writes or updates the PRD and backlog |
| `/startup-kickoff:team` | Sets up the team, or adds and removes roles |
| `/startup-kickoff:architecture` | Writes draft 0; run again with `detail` to settle open decisions |
| `/startup-kickoff:workspace` | Sets up Jira, Confluence or GitHub Issues from the backlog |

It works best in Claude Code, in an empty folder, with Python 3.9 or later installed.

## What it runs, writes and sends

- It runs one bundled Python script, `scripts/startup_kickoff.py`, which uses only the standard library and makes no network requests. The project it creates also gets two small scripts, `tools/epic.py` for the state of each story and `tools/sprint.py` for the progress page and reports, which work the same way.
- It writes only inside the project folder and never overwrites a file you edited.
- The plugin has no server and collects no data. Your answers stay in `.startup-kickoff/config.json` in your project.
- Claude may search the web to check cloud services and prices.
- Jira, Confluence and GitHub Issues are used only if you choose them, through your own connections, after you approve the plan.

Source, examples and issues: [github.com/malshreef/startup-kickoff](https://github.com/malshreef/startup-kickoff). MIT licensed.
