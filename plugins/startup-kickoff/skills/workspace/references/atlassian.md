# Setting up Jira and Confluence

## 1. Access

Look for Atlassian tools in this session. If there are none, ask the founder to connect them; you cannot sign in for them.

- **Claude Code:** `claude mcp add --transport http atlassian https://mcp.atlassian.com/v2/mcp`, then `/mcp` in a session to sign in.
- **claude.ai, desktop or a cloud session:** add the Atlassian connector in the connector settings.

Check [Atlassian's current instructions](https://support.atlassian.com/atlassian-ai-gateway/docs/get-started-with-the-atlassian-remote-mcp-server/) if the address is refused; it has changed before. If the founder has no Atlassian site, they create one themselves. Check the free plan's current limits with them.

The founder signs in on Atlassian's own page, never in the chat.

## 2. The right site

List the sites the connection reaches, and name the one you will use. If it is the wrong one, the founder has to sign in again and pick the right site. Then list its projects and spaces, so you don't duplicate or touch anything.

## 3. Permission to create a project

Creating a project needs the `manage_jira` permission group, which is [off by default](https://support.atlassian.com/atlassian-ai-gateway/docs/supported-tools/) and turned on by an Atlassian admin. After it is turned on, the tools may appear only in a new session. Without it, the founder creates an empty project with the key from the config, and you fill it.

## 4. The plan to approve

Show it before you create anything:

- the site, and the project name and key
- a Kanban board with To do, In progress, Blocked, In review and Done
- releases: MVP, v1, Later
- the number of epics and stories, with epics on the timeline
- with Confluence: one space with PRD, Decisions, Design, Release notes, Runbooks and, with sprints, Sprint progress with a report under it for each sprint

## 5. Create

- Jira gives out numbers in order and never reuses them. To keep `KEY-1` in the backlog equal to `KEY-1` in Jira, use an empty project and create the stories first, in key order, one at a time. Then create the epics and link the stories to them.
- If the numbers cannot match, put the backlog key at the start of each summary and tell the founder.
- Put acceptance criteria in the description as a list.
- In a team-managed project, turning on Releases and adding the Blocked and In review columns may need a click in the project settings. Give the founder the exact place.
- In Confluence, say at the top of each page which file is the original.

## 6. Check

Compare the counts with the backlog. Open the first story, the last story and one epic, and check the parent, release and criteria.
