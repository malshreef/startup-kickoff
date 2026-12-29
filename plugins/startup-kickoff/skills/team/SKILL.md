---
name: team
description: Set up or change a project's agent team. Asks about design, DevOps, data, monitoring, mobile technology and AI, then writes only the roles the project needs, with a picture of the structure. Use when someone wants an agent team, or wants to add or remove a role.
---

# Set up the team

Every project starts from the same small core: a product manager (the main session), an architect, a backend engineer, a developer for each kind of screen, a QA engineer, a domain expert and a security reviewer. Everything else has to be earned by an answer below. A role the project does not need costs time and tokens on every story, so when in doubt leave it out; `docs/team/TEAM.md` says when to add it.

Read `docs/PRD.md` first if it exists, and `.startup-kickoff/config.json` if the team already exists. When changing an existing team, ask only about the change.

**If `interview.mode` is set in `.startup-kickoff/config.json`, the founder has been interviewed.** Use `parameters` there, don't ask the questions below, and don't ask for the approvals marked *(standalone)*. A gap becomes an assumption in the document.

## Questions

Ask in groups, with the `AskUserQuestion` tool when it is available. Skip what is already known. Use plain text for the open ones.

**The project** (usually known from the PRD)
- Name, one-sentence pitch, and what to call the founder.
- Field, for the domain expert. Be specific: "clinic scheduling in Germany" makes a better expert than "health".
- What customers and staff use: web app, phone app, internal admin site, API, command line tool. → `surfaces`
- Languages of the interface, and whether any reads right to left.

**Phone app** (only with a phone app)
- Technology. → `mobile.tech`
  - Flutter: one codebase, full control of how it looks. A good default for a small team.
  - React Native: one codebase in TypeScript. Best when the web app uses React or the team knows it.
  - Native Swift and Kotlin: two codebases, about twice the work. For apps that depend heavily on the device.
  - Kotlin Multiplatform: shared logic in Kotlin. Best when the team already builds for Android.
- iPhone, Android or both. → `mobile.platforms`

**Design and UX** → `team.design`
- `none`: internal tools, APIs, or a ready-made component library.
- `one`: one product designer. The default when customers see screens.
- `full`: a UX and a UI designer, when the experience is what sells the product.

**DevOps** → `team.devops`, `environments`
- `none`: a managed platform deploys it; the backend engineer looks after it.
- `one`: a DevOps engineer. The default with two environments.
- `full`: adds a release and a reliability engineer, for app stores, paying customers or strict uptime.
- Environments, in the order work moves through them, ending with `production`. The default is `["dev/test", "production"]`; one is enough for a prototype.

**Data** → `team.data`
- `none`: a prototype or an internal tool.
- `analyst`: a product analyst decides what to measure before each epic is built.
- `full`: adds a data engineer, when data is part of the product or a business in itself.

**Monitoring after launch** → `team.monitoring`
- Should an agent check production every day and report bugs and improvement ideas? It starts at go-live and is read-only.

**Sprints** → `sprint.days`
- `7`: one week, weekend included. The default. A page shows what is done, in progress, held up and waiting for the founder, and each sprint ends with a one-page report.
- `14`: two weeks. `0`: no sprints, for a very small project.

**AI in the product** → `team.ai`
- Does a feature depend on an AI model's answers? Using agents to build the product does not count.

Before these groups, ask how big the team should be: the core only, what you recommend for this project (name the roles), the extended team with every group, or group by group. Ask about each group only in the last case.

## Build

The generator is `"${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py"`. It needs Python 3.9 or later. Try `python3`, then `python`, then `py -3`. If none works, tell the founder how to install Python and stop; do not write the files by hand.

1. For a new team without a config run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py" init .`, which writes `.startup-kickoff/config.json` and prints the allowed values. Fill it in from the answers. `project.key` is the short code for stories, such as `SHOP`; use the one already in `docs/backlog.csv`. Leave `tracker`, `cloud`, `interview` and `parameters` as they are; other steps set them. Use `roles.add` and `roles.remove` for anything the answers don't cover.
2. Run it with `plan .` and show the founder the team: who is on it, why, and who was left out. Ask for a yes *(standalone)*.
3. Run it with `build .`.
4. Look at `docs/team/team.svg` and link the founder to `docs/team/TEAM.md`.

The generator never overwrites a file the founder edited. It puts the new version in `.startup-kickoff/pending/`. If that happens, show the differences and merge what the founder wants, then delete that folder.

Read `CLAUDE.md` and add to its rules anything the PRD says must always hold, such as a legal limit or a promise to customers. Keep it to a few lines.
