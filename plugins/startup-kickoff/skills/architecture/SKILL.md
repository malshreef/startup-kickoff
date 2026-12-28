---
name: architecture
description: Choose a cloud provider and shape for a new system, and write architecture draft 0 with a diagram, assumptions and a cost range. Run it again later to turn the draft into detailed decisions. Use for a first system design, a cloud choice, or detailing an earlier draft.
argument-hint: "[detail]"
---

# Draft the architecture

Arguments: $ARGUMENTS

Read `docs/PRD.md` and `.startup-kickoff/config.json` if they exist. Without a PRD, ask what the product does, who uses it and how many people to expect. If `docs/architecture/ARCHITECTURE.md` exists, or the argument is `detail`, go to "Detail it" below.

**If `interview.mode` is set in `.startup-kickoff/config.json`, the founder has been interviewed.** Use `parameters` there, don't ask the questions below, and don't ask for the approvals marked *(standalone)*. A gap becomes an assumption in the document.

## Questions for draft 0

Ask these with the `AskUserQuestion` tool when it is available, three or four at a time, with your recommendation for this project first. Always ask the ones in bold; ask the rest when the founder wants detail.

1. **Cloud.** AWS, Google Cloud, Azure, a simpler platform such as Vercel, Cloudflare or Supabase, their own server, or "recommend one". Ask what they already know, have credits for, or must use.
2. **Shape.**
   - Serverless: costs almost nothing when idle and grows by itself. Harder with long jobs or steady heavy load.
   - One application in a container: easiest to understand and move. Costs a little even when idle.
   - Managed platform: least to run. Less control, and leaving takes work.
   - Separate services from day one: only with several teams or parts that clearly grow differently. Advise against it otherwise.
3. **Where must the data live?** Think of customers' countries, privacy law and contracts.
4. **Monthly budget before there is income.**
5. Users in the first year: tens, thousands, or more. Are there sudden peaks?
6. Languages and frameworks the founder knows or prefers.
7. Sign-in: email, phone, Google or Apple, company accounts.
8. Outside systems: payments, messaging, maps, AI models, an existing database.
9. What hurts most if it breaks: lost data, downtime, wrong results, or a leak?

## Write draft 0

1. Check that each service you name is available in the chosen region and what it costs now, on the provider's own pages. Link them. If you cannot check, mark it as an assumption. Do not quote prices from memory.
2. Fill in [the template](references/architecture-template.md) and save it as `docs/architecture/ARCHITECTURE.md`. Use the fewest parts that serve the MVP.
3. Record the cloud and shape in `docs/adr/0001-cloud-and-shape.md`: the situation, the decision, the options rejected and why, and what would make us change it.
4. Set `cloud` in `.startup-kickoff/config.json`, for example `AWS, serverless, eu-central-1`, and run `python3 "${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py" build .` so the team's files use it. Use `python` or `py -3` if `python3` is missing. If the config does not exist yet, offer `/startup-kickoff:team` instead.
5. If the answers call for a role the team lacks, such as a DevOps engineer for three environments, say so and offer to add it.

Show the founder the diagram, the cost range, and the three assumptions that matter most.

## Detail it

Do this when the founder asks, or before the first epic that needs infrastructure.

1. List the open assumptions and undecided parts, ordered by how much work depends on each.
2. Take them one at a time: give two or three real options with cost and consequences, recommend one, and ask. Decide small reversible things yourself and list them.
3. Write an ADR for each decision that is costly to reverse. Move settled items out of the assumptions table, update the diagram, and raise the draft number.
4. Add what the template leaves for later: the data model, the interfaces between parts, permissions, failure and recovery, and a cost estimate for each environment.

Creating accounts, buying anything and deploying are not part of this skill.
