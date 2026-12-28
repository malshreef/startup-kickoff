---
name: prd
description: Interview a founder and write the smallest useful PRD, with a backlog of epics and stories that have testable acceptance criteria. Use when someone wants a PRD, product brief, MVP scope or backlog.
---

# Write the first PRD

The goal is the smallest document a team can build from. A page that is right is worth more than ten that are guessed.

If the founder has notes, a deck or an earlier PRD, read them first and ask only about the gaps. If `docs/PRD.md` exists, update it; never start over without asking.

**If `interview.mode` is set in `.startup-kickoff/config.json`, the founder has been interviewed.** Use `parameters` there, don't ask the questions below, and don't ask for the approvals marked *(standalone)*. A gap becomes an assumption in the document.

## Questions

Always ask the ones in bold; ask the rest when the founder wants detail. Ask the open ones in plain text, one at a time, and follow up once when an answer is vague: "everyone" is not a customer, and "easy to use" is not a feature.

**Problem and customer**
1. **Who has the problem, and what do they do about it today?**
2. **What is the one thing the first version must do well?**
3. How do you know the problem is real? Conversations, your own experience, or a guess?
4. What would make someone switch from what they use now?

**First version**
5. **How do customers use it: web, phone app, API, something else?** And who runs it behind the scenes?
6. **What is deliberately not in the first version?** Offer three things you would cut.
7. Walk me through one customer, from hearing about it to getting the result.

**Business and limits**
8. **How will it make money, or how will you know it is working?** Offer options.
9. Where are the customers, and in which languages?
10. Does it handle personal, health, payment or children's data? Is the field regulated?
11. When do you want the first real user, and what is the monthly budget?
12. What does it have to connect to?

If the founder cannot answer 1 or 2, stop collecting features. Help them settle those two first.

## Write

1. Fill in [the PRD template](references/prd-template.md) and save it as `docs/PRD.md`. Leave out a section that has nothing to say. Mark every guess of yours as an assumption. Never invent market sizes, quotes or statistics; look a figure up and link it, or leave it out.
2. Show the founder the scope: MVP, next and later. Get a yes before you write stories *(standalone)*.
3. Write `docs/backlog.csv` as [the backlog format](references/backlog-format.md) describes. Agree a short project key first, such as `SHOP`; it starts every story's number and later becomes `project.key`. Keep the MVP to about 3 to 6 epics and 10 to 30 stories. Later releases need only a few lines.
4. Read the backlog again and fix any story without its own ID, a parent that is one of the epics, a release or criteria, and any epic without stories.

Close with the MVP in one sentence, the number of epics and stories, and the two or three assumptions most likely to be wrong, each with the cheapest way to test it. Offer the next step, `/startup-kickoff:team`.
