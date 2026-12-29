---
name: sprint
description: Plan a sprint, show its progress, or close it with a report. Use when the founder asks what is done, in progress or next, or wants a sprint planned or reported.
---

Arguments: `plan`, `update` or `close`. Without one, do an update. The request: $ARGUMENTS

A sprint is {{sprint_length}}. The files are `docs/sprints/PROGRESS.md`, one page that is always current, and `docs/sprints/sprint-<number>.md`, one report for each sprint. Take each status from `epics/`, never from memory. If a status is wrong there, correct it there first.

A story is done only when its checks passed, its code is merged and, if the founder can see or try it, the founder accepted it.

## Update

1. Check that `epics/` matches what is really built and merged.
2. Write `PROGRESS.md` again, in this order:
   - the sprint's number, first and last day, goal, days left and today's date
   - how many stories are done, for the sprint and for the first release: "3 of 8 done"
   - **Waiting for you**: stories to try and accept, and pull requests to merge
   - **Held up**: each blocked story, why, and who it waits for
   - **Stories in this sprint**: a table with Story, What it is in plain words, Status, Waiting for, and Proof
3. Count the rows again and check that the numbers match the table.
4. Tell the founder in a few lines what is done, what waits for them and what is held up. Link the page.

## Plan

1. Close the last sprint first, if one is open.
2. Propose the stories: what was carried over, then the next ones by release, priority and dependency. Choose what the last sprint shows the team can finish. For the first sprint, take the first epic's thinnest working path.
3. Show the list and a one-sentence goal, and get the founder's yes. Then start the sprint's report with the dates, the goal and the planned stories, and do an update.
4. When a story is added or dropped during the sprint, write the date and the reason in the report.

## During the sprint

Write down what the report needs when it happens: what the founder decided, what went well, what slowed the work, and what to do differently. Write causes, not blame.

## Close

1. Do an update, and go through every story that is not done. Say why, in plain words.
2. Finish the report: how many planned stories are done, **Done** with the proof, **Not done** with the reason, **Changes to the plan**, **What the founder decided**, **What went well**, **What slowed us down**, and **What we change next** with one or two changes, not a list.
3. Leave the report as it is after that day. It shows how the sprint ended.
4. Give the founder the report and a proposed list for the next sprint.
