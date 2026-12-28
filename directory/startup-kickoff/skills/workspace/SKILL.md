---
name: workspace
description: Choose where a project's work is tracked and set it up, with Jira and Confluence, Jira alone, GitHub Issues, or files only. Checks access, then creates the project from the backlog after approval. Use when someone wants Jira, Confluence or GitHub Issues for a new project.
---

# Set up the workspace

Needs `docs/backlog.csv`. If it is missing, offer `/startup-kickoff:prd` first.

If `interview.mode` is set in `.startup-kickoff/config.json`, the founder already chose the tracker, so don't ask again. The yes to the plan is still needed.

## Ask

**Where should the work be tracked?**
- Files only: nothing to set up. The backlog and evidence stay in the repository. Recommend it for a founder working alone.
- GitHub Issues: when the code is on GitHub and everyone is there anyway.
- Jira: a board, releases and a timeline for people who don't read code.
- Jira and Confluence: also a readable home for the PRD, decisions and release notes.

Whatever they choose, `docs/` stays the original and `epics/` holds the evidence for each check. The tracker shows status.

Set `tracker` in `.startup-kickoff/config.json` to `files`, `github`, `jira` or `jira-confluence`, then update the lines about the tracker in `CLAUDE.md` and `.claude/agents/product-manager.md`, as [the build guide](../team/references/build.md) describes. For files only, you are done.

## Jira and Confluence

Follow [the Atlassian guide](references/atlassian.md). In short: get access, check it reaches the right site, show the plan, get a yes, create, verify.

## GitHub Issues

Check that this session can reach GitHub and that the repository exists. If it can't, ask the founder to connect GitHub; you cannot sign in for them. Show the plan: one label per epic, one milestone per release, one issue per story with its key at the start of the title. After a yes, create them in backlog order, and skip any whose key already exists.

## Always

- **Look before you create.** List what is there first. Other projects on the same site or account are not yours to change.
- **Get one clear yes** for the whole plan: the site or repository by name, the project key, and the number of items. Creating dozens of items is hard to undo and may notify people.
- If it stops half way, compare what exists with the backlog and create only what is missing.
- At the end, count what was created against the backlog and open two or three items to check them. Give the links, and list what the founder still has to do by hand.
