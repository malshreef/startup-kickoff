---
name: monitor-production
description: Run the daily check of production after go-live and report bugs and improvement ideas. Use on the daily schedule or when asked how production is doing.
---

1. Confirm that a production version is live in `docs/release/`. If none is, say so and stop.
2. Start the `production-monitor` agent for the period since the last report in `docs/monitoring/`, and have it save today's report there.
3. Check that each bug has evidence, and drop any item that has none.
4. Give the founder the short result: anything urgent first, then at most five items, each with a suggested next step.
5. Propose a story for each item that needs work. Add it to `docs/backlog.csv` only when the founder agrees.
