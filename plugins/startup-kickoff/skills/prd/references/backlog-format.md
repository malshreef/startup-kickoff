# Backlog format

`docs/backlog.csv` is UTF-8 with these nine columns, in this order. It can be imported into Jira, and `tools/epic.py` reads it.

```csv
Issue Type,Issue ID,Summary,Description,Acceptance Criteria,Priority,Release,Parent,Labels
Epic,E1,E1 — Book a visit,Everything a customer needs to book.,,Highest,MVP,,
Story,SHOP-1,Pick a free slot,"As a customer, I want to see free slots, so that I can choose one.","Shows only slots that are free now; Shows times in the customer's time zone; If no slot is free this week, offers the next free day",Highest,MVP,E1,
```

- Epics are `E1`, `E2` and so on. Put them all before the stories.
- Stories use the project key: `SHOP-1`, `SHOP-2`. Never reuse or renumber a key.
- `Release` is `MVP`, `v1` or `Later`. `Parent` is the epic's ID.
- `Priority` is `Highest`, `High`, `Medium` or `Low`.
- Separate acceptance criteria with `; `. Write two to five per story.
- Quote a field that contains a comma, a quote or a line break. Write the file with a CSV library, not by joining text.

**A good criterion** can fail. "Works fast" cannot be tested; "the list appears within 2 seconds with 500 items" can. Include at least one criterion for what happens when something goes wrong.

**A good story** can be built and checked by itself, and a customer or the founder would notice it is there. If it needs more than five criteria, split it.

**The first epic** is the thinnest working path through the product, with sign-in and deployment only as far as that path needs them.
