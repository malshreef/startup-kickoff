---
name: run-epic
description: Work one epic through to finished with the agent team. Use when asked to start, continue or finish an epic such as E3.
---

Arguments: an epic ID and a release, for example `E3 MVP`. The release defaults to MVP.

Read `.claude/agents/product-manager.md` and act as that product manager in this session, for the epic and release given: $ARGUMENTS

Do not hand the product manager role to a subagent. This session has to hold it, so that it can start the specialists and talk to the founder.

If `epics/<ID>.json` exists, continue from it. Otherwise start the epic.
