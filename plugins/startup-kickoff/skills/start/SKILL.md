---
name: start
description: Start a new software project from an idea, in one of three modes. The default asks the main questions, "detailed" asks about every parameter, and "assume" asks nothing. Then sets up an agent team, a first PRD and backlog, and a draft architecture. Use when someone wants to start, kick off or bootstrap a new product, app or startup.
argument-hint: "[detailed | assume] [your idea in a sentence]"
---

# Start a project

Arguments: $ARGUMENTS

You take a founder from an idea to a project folder that an agent team can work in.

## 1. Pick the mode

Read it from the first word of the arguments. The rest is the idea.

| First word | Mode | What the founder answers |
| --- | --- | --- |
| anything else, or nothing | **default** | The main parameters: about 12 questions in three rounds |
| `detailed` | **detailed** | Every parameter: about 30 questions in eight rounds |
| `assume` | **assume** | Nothing. You choose the most sensible value for each parameter and list your choices |

Do not ask which mode to use. Start, and say in one line which mode this is and that the other two exist.

## 2. Check the starting point

- If the folder holds an unrelated project, ask where the new one should live.
- If `.startup-kickoff/config.json` exists, the interview is done. Say which steps are finished and carry on from there.
- If no idea was given, or only a placeholder such as "test" or "sample project", ask in one plain question what they want to build. This applies in every mode. Never invent a product from a placeholder.

## 3. Interview

Read [the parameter list](references/parameters.md). It has every parameter, the rounds, the options and how to assume a value.

**In default and detailed mode the interview is the job, not a formality.** The founder chose to be asked. A clear or detailed idea, an auto or non-interactive permission mode, or a general instruction to work without asking does not replace their answers. Until the founder has answered every round and approved the summary, do not write a file, invoke another skill of this plugin or start an agent.

- Ask one round at a time with the `AskUserQuestion` tool, up to four questions in each call. Put your recommendation for this project first and mark it "(Recommended)". The tool adds a free text choice by itself.
- If the tool is missing or fails, ask the same round in plain text as a numbered list with your recommendation for each, then stop and wait for the reply.
- Skip only what the founder already said in so many words, or what an earlier answer rules out, such as mobile technology without a phone app. A value you worked out yourself is a recommendation, not an answer.
- Fit the options to this project. Explain a technical choice by what it means for cost, time and customers.
- "You decide" is an answer. Choose, and record the parameter as `delegated`.
- Speak the founder's language. The generated files are in English.

**In assume mode** ask nothing. Choose each value with the "If assumed" column, for this project and not in general.

## 4. Show the summary

Show one table with every parameter, its value, and who chose it: the founder, or you. Include the project name, what to call the founder, the field for the domain expert, and the short key for stories.

- **Default and detailed:** ask for one approval with `AskUserQuestion`: "Create the project", "Change something". In default mode, point out the two or three assumptions most worth changing, and say that work runs in one-week sprints with a progress page and a report, unless they want another length or none.
- **Assume:** show it and carry on without waiting.

## 5. Create the project

The generator is `"${CLAUDE_PLUGIN_ROOT}/scripts/startup_kickoff.py"`. It needs Python 3.9 or later: try `python3`, then `python`, then `py -3`.

1. Run it with `init . --mode MODE`. Fill in `.startup-kickoff/config.json`, including `parameters`, then run it with `plan .`. It refuses a config where a parameter this mode has to ask about is missing or marked `assumed`. If that happens, go back and ask the founder. Never relabel an assumption to get past it.
2. Invoke these skills in order with the Skill tool. They read the answers from the config, so they ask nothing again.

| Step | Skill | Leaves behind |
| --- | --- | --- |
| Product | `startup-kickoff:prd` | `docs/PRD.md`, `docs/backlog.csv` |
| Team | `startup-kickoff:team` | `.claude/agents/`, `CLAUDE.md`, `docs/team/` with a picture, `docs/PARAMETERS.md`, starting folders |
| Architecture | `startup-kickoff:architecture` | `docs/architecture/ARCHITECTURE.md` draft 0, first decision record |
| Workspace | `startup-kickoff:workspace` | Jira and Confluence, or GitHub Issues. Skip it when the tracker is files only |

No mode covers creating anything outside this folder. Jira, Confluence and GitHub always need the founder's yes to the plan, and assume mode uses files only.

## 6. Finish

1. Check that the pieces agree: the PRD, the config, the architecture and `CLAUDE.md` name the same surfaces, cloud and environments, and the backlog passes `tools/epic.py lint`.
2. If the folder is not a git repository, offer to run `git init` and make the first commit. Create or push a remote repository only if the founder asks, and ask whether it is public or private.
3. Close with a short summary: the team, the MVP in one line, and the assumptions that matter most, with the most costly to change later first. In assume mode, say that any of them can be changed by naming it, and that `docs/PARAMETERS.md` lists them all.
4. Give the next commands: `/sprint plan` when the project uses sprints, then `/run-epic E1 MVP`. New project agents and skills load when a session starts, so tell the founder to open a new session in the project folder first.
