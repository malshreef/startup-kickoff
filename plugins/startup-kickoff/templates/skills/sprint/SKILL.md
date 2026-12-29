---
name: sprint
description: Plan a sprint, show its progress, or close it with a report. Use when the founder asks what is done, in progress or next, or wants a sprint planned or reported.
---

Arguments: `plan`, `update` or `close`. Without one, do an update. The request: $ARGUMENTS

A sprint is {{sprint_length}}. The tool is `python3 tools/sprint.py` (`python` on Windows). It takes each status from `epics/`, so correct the tracker first if a status is wrong. Never edit the pages by hand.

## Update

1. Check that `epics/` matches what is really built and merged. Fix it with `tools/epic.py`, never the page.
2. Run `sprint.py update`. Read `docs/sprints/PROGRESS.md` as the founder would.
3. Tell the founder in a few lines: how many stories are done, what waits for them, and what is held up and by whom. Link the page.

## Plan

1. Close the last sprint first, if one is open.
2. Propose the stories: what was carried over, then the next ones by release, priority and dependency. Choose what the last sprint shows the team can finish. For the first sprint, take the first epic's thinnest working path.
3. Show the list and a one-sentence goal, and get the founder's yes. Then run `sprint.py plan KEY KEY --goal "…"`.
4. For a change during the sprint, run `sprint.py add` or `sprint.py drop` with the reason. The report shows it.

## During the sprint

Save what the report needs when it happens: `sprint.py note decision "…"` for what the founder decided, and `good`, `slow` or `change` for what went well, what slowed the work, and what to do differently. Write causes, not blame.

## Close

1. Run `sprint.py update` and go through every story that is not done. Say why, in plain words.
2. Add the missing notes. Name one or two changes for the next sprint, not a list.
3. Run `sprint.py close`. The report keeps the statuses of that day.
4. Give the founder the report and a proposed list for the next sprint.
{{#if jira}}

## Jira

- Jira shows each story's status. Change it in the same step as the tracker: To do, In progress, In review, Blocked with a comment naming who it waits for, and Done with one line of proof. A story that waits for the founder is In review.
- If the board has sprints, use them. If not, put the label `sprint-<number>` on each story. Setting labels replaces the whole list, so send the existing ones too.
{{/if}}
{{#if confluence}}
- Keep one page called "Sprint progress" and update that same page, so its address never changes. Put each sprint's report under it. Link each story to Jira with a smart link, so its status stays live.
{{/if}}
{{#if github}}

## GitHub Issues

Put the label `sprint-<number>` on each story's issue. Close an issue only when its story is done, with one line of proof.
{{/if}}

## Every day

Offer once to schedule this skill with `update` each evening, and with `close` on the last day. A scheduled run writes to the founder only when something waits for them or the sprint has ended.
