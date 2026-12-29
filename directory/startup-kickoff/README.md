# Startup Kickoff

Takes you from an idea to a project folder an agent team can build. It interviews you about the product, the team and the platform, shows a summary for your approval, then writes a first PRD and backlog, an agent team with only the roles your project needs, and a draft architecture.

## Use

| Command | What it does |
| --- | --- |
| `/startup-kickoff:start <idea>` | Asks about 10 main questions, then creates the project |
| `/startup-kickoff:start detailed <idea>` | Asks about every parameter, around 30 questions |
| `/startup-kickoff:start assume <idea>` | Asks nothing and lists what it assumed |
| `/startup-kickoff:prd` | Writes or updates the PRD and backlog |
| `/startup-kickoff:team` | Sets up the team, or adds and removes roles |
| `/startup-kickoff:architecture` | Writes draft 0; run again with `detail` to settle open decisions |

The project also gets `/sprint`: it plans one-week sprints, keeps a page with what is done, held up and waiting for you, and writes a short report when a sprint ends.

It works best in Claude Code, in an empty folder.

## Examples

- `/startup-kickoff:start an app that lets neighbours lend and borrow tools` asks about 10 questions, then writes the PRD, backlog, agent team and draft architecture.
- `/startup-kickoff:start assume a booking page for a small dental clinic` asks nothing, and lists every choice it made in `docs/PARAMETERS.md`.
- `/startup-kickoff:team add a DevOps engineer` adds one role to a project you already started, and updates who owns which files.

## What it runs, writes and sends

- It is instructions and templates only. It contains no scripts, hooks or servers.
- It writes only inside the project folder. That includes a `CLAUDE.md` with the project's rules and agents in `.claude/agents/`, which Claude Code reads when you work in that folder. It shows you the change before it replaces a file that already exists.
- It collects no data. Your answers stay in `.startup-kickoff/config.json` in your project.
- Claude may read public web pages to check cloud services and prices.
- It sends nothing to other services, installs nothing, and sets up no schedule or background task.

## If something goes wrong

- **The new agents, `/run-epic` or `/sprint` are missing:** open a new session in the project folder. They load when a session starts.
- **It stopped half way:** run `/startup-kickoff:start` again in the same folder. It carries on from your saved answers.
- **Anything else:** [open an issue](https://github.com/malshreef/startup-kickoff/issues).

Source, examples and issues: [github.com/malshreef/startup-kickoff](https://github.com/malshreef/startup-kickoff). MIT licensed.
