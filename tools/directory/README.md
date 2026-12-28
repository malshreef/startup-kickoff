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

It works best in Claude Code, in an empty folder.

## Examples

- `/startup-kickoff:start an app that lets neighbours lend and borrow tools` asks about 12 questions, then writes the PRD, backlog, agent team and draft architecture.
- `/startup-kickoff:start assume a booking page for a small dental clinic` asks nothing, and lists every choice it made in `docs/PARAMETERS.md`.
- `/startup-kickoff:team add a DevOps engineer` adds one role to a project you already started, and updates who owns which files.

## What it runs, writes and sends

- It is instructions and templates only. It contains no scripts, hooks or servers.
- It writes only inside the project folder. That includes a `CLAUDE.md` with the project's rules and agents in `.claude/agents/`, which Claude Code reads when you work in that folder. It shows you the change before it replaces a file that already exists.
- It collects no data. Your answers stay in `.startup-kickoff/config.json` in your project.
- Claude may search the web to check cloud services and prices.
- Jira, Confluence and GitHub Issues are used only if you choose them, after you approve the plan. The plugin adds no server or connector. For Jira and Confluence it uses the Atlassian connector from Claude's directory, if you have connected it; for GitHub it uses the access your session already has.

## If something goes wrong

- **The new agents or `/run-epic` are missing:** open a new session in the project folder. They load when a session starts.
- **It stopped half way:** run `/startup-kickoff:start` again in the same folder. It carries on from your saved answers.
- **Anything else:** [open an issue](https://github.com/malshreef/startup-kickoff/issues).

Source, examples and issues: [github.com/malshreef/startup-kickoff](https://github.com/malshreef/startup-kickoff). The edition there uses a small script to write the team files, so it is faster and also draws the team as a picture file. MIT licensed.
