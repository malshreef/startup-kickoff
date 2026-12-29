# Contributing

Ideas, bug reports and pull requests are welcome.

## Where things are

| Path | What it holds |
| --- | --- |
| `plugins/startup-kickoff/skills/` | The interviews: what to ask, and what to do with the answers |
| `plugins/startup-kickoff/templates/` | The agents, rules, tracker and sprint pages that are written into a project |
| `plugins/startup-kickoff/scripts/startup_kickoff.py` | Picks the roles, fills in the templates and draws the picture |
| `examples/` | Two finished teams, rebuilt by `examples/refresh.py` |
| `directory/` | The edition without scripts for Claude's plugin directory. Built by `tools/build_directory_edition.py`; never edit it by hand |
| `tests/` | Run with `python3 -m unittest discover tests` |

## Rules

- Python 3.9, standard library only. It has to run on Windows, macOS and Linux.
- A generated file never mentions a role that is not on the team. The tests check this for every combination.
- Never overwrite a file the founder edited.
- Do not write prices, version numbers or legal rules into a template. Tell the agent to look them up.
- A new role needs a reason a founder would recognise, one clear duty, its own paths, and a line in `LATER` on when to add it.

## Template syntax

`{{name}}` inserts a value. `{{#if a|b}} … {{else}} … {{/if}}` keeps text when any of the names is true, and `!a` means not. Names are the roles, the surfaces, and the facts in `KNOWN_FACTS`. An unknown name is an error.
