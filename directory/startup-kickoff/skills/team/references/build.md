# Building the team files

Follow this in order. The files must agree with each other, so work out the team and the values first and write second.

## 1. The config

`.startup-kickoff/config.json` holds the answers. Start from this:

```json
{
  "version": 1,
  "project": {
    "name": "",
    "pitch": "",
    "founder": "",
    "domain": "",
    "languages": [
      "English"
    ],
    "rtl": false,
    "key": "APP"
  },
  "surfaces": [
    "web"
  ],
  "mobile": {
    "tech": "",
    "platforms": [
      "ios",
      "android"
    ]
  },
  "team": {
    "design": "none",
    "devops": "none",
    "data": "none",
    "ai": false,
    "monitoring": false
  },
  "roles": {
    "add": [],
    "remove": []
  },
  "environments": [
    "production"
  ],
  "sprint": {
    "days": 7
  },
  "cloud": "",
  "interview": {
    "mode": ""
  },
  "parameters": {}
}
```

Allowed values:

- surfaces: `web`, `admin`, `mobile`, `api`, `cli`
- platforms: `ios`, `android`
- design: `none`, `one`, `full`
- devops: `none`, `one`, `full`
- data: `none`, `analyst`, `full`
- mobile tech: `flutter`, `react-native`, `native`, `kotlin-multiplatform`

- `project.name`, `pitch`, `founder` and `domain` are required. `project.key` is 2 to 10 capital letters or digits, starting with a letter.
- `mobile.tech` and `mobile.platforms` matter only when `surfaces` has `mobile`.
- `environments` are different names, in the order work moves through them, ending with `production`.
- `sprint.days` is 7, 14 or 0. 0 means no sprints.
- `interview.mode` is `default`, `detailed` or `assume`, or empty when there was no interview.
- `parameters` holds each answer as `{ "value": "…", "from": "founder" }`, where `from` is `founder`, `delegated` or `assumed`.

**Stop if the interview is incomplete.** These are the main parameters: `customer`, `first_version`, `surfaces`, `languages`, `team_size`, `mobile_tech`, `monitoring`, `cloud`, `shape`, `environments`, `budget`. These are the detailed ones: `evidence`, `out_of_scope`, `business_model`, `deadline`, `design`, `devops`, `data`, `ai`, `personal_data`, `regulation`, `data_location`, `worst_failure`, `stack`, `sign_in`, `integrations`, `scale`, `sprint`, `mobile_platforms`, `mobile_device`. In default mode every main parameter must be present and none may be `assumed`. In detailed mode the same holds for all of them. In assume mode all must be present. Skip `mobile_tech`, `mobile_platforms` and `mobile_device` without a phone app. If something is missing, go back and ask the founder. Never relabel an assumption to get past this.

## 2. The roles

The product manager is always there and is the main session. The core is `architect`, `backend-engineer`, `qa-engineer`, `domain-expert` and `security-reviewer`. Then add:

| When | Add |
| --- | --- |
| `surfaces` has `web` or `admin` | `web-developer` |
| `surfaces` has `mobile` | `mobile-developer` |
| `team.design` is `one` | `product-designer` |
| `team.design` is `full` | `ux-designer`, `ui-designer` |
| `team.devops` is `one` | `devops-engineer` |
| `team.devops` is `full` | `devops-engineer`, `release-engineer`, `reliability-engineer` |
| `team.data` is `analyst` | `product-analyst` |
| `team.data` is `full` | `product-analyst`, `data-engineer` |
| `team.ai` is true | `ai-engineer` |
| `team.monitoring` is true | `production-monitor` |

Last, apply `roles.add` and `roles.remove`. Refuse a team that breaks one of these rules, and say why:

- `architect` and `qa-engineer` always stay, and at least one of backend-engineer, web-developer, mobile-developer, ai-engineer is on the team.
- Use `product-designer`, or `ux-designer` with `ui-designer`, never a mix. A designer needs a screen to design.
- `data-engineer` needs `product-analyst`.
- `web-developer` needs `web` or `admin`; `mobile-developer` needs `mobile`.

## 3. Who owns which files

Take the rows that apply. "Or" names who takes over when the first role is not on the team. When none of them is, the owner is the first of backend-engineer, web-developer, mobile-developer, ai-engineer on the team.

| Path | Owner | What it holds | When |
| --- | --- | --- | --- |
| `docs/adr/` | architect | decisions that are costly to reverse | always |
| `docs/architecture/` | architect | how the system fits together | always |
| `docs/contracts/` | architect | interfaces between the parts | always |
| `docs/design/ux/` | ux-designer | flows, states and wording | with ux-designer |
| `docs/design/ui/` | ui-designer | design system and screens | with ui-designer |
| `docs/design/` | product-designer | flows, wording, design system and screens | with product-designer |
| `apps/mobile/` | mobile-developer | the phone app and its own tests | `mobile` |
| `apps/web/` | web-developer | the web app and its own tests | `web` |
| `apps/admin/` | web-developer | the internal admin site and its own tests | `admin` |
| `apps/cli/` | backend-engineer | the command line tool and its own tests | `cli` |
| `server/` | backend-engineer | business logic, storage and APIs, with unit tests | always |
| `ai/` | ai-engineer | prompts, model calls and evaluation sets | with ai-engineer |
| `data/` | data-engineer | event collection, analytics store and quality checks | with data-engineer |
| `docs/data/` | product-analyst | tracking plans, metrics and insights | with product-analyst |
| `infra/` | devops-engineer | environments described in code | always |
| `.github/` | devops-engineer | automated checks and deployment | always |
| `infra/monitoring/` | reliability-engineer | dashboards and alerts | with reliability-engineer |
| `docs/runbooks/` | reliability-engineer | what to do when something breaks | with reliability-engineer |
| `docs/release/` | release-engineer, or devops-engineer | release notes and rollback steps | always |
| `tests/acceptance/` | qa-engineer | one test per acceptance criterion | always |
| `tests/fixtures/` | qa-engineer | sample data without real people | always |
| `docs/domain/` | domain-expert | rules of the field, with sources | with domain-expert |
| `docs/monitoring/` | production-monitor | daily production reports | with production-monitor |
| `docs/sprints/` | product-manager | sprint plan, progress page and reports | `sprint.days` is not 0 |
| `epics/` | product-manager | live state and evidence of each epic | always |
| `docs/PRD.md` | product-manager | the product | always |
| `docs/backlog.csv` | product-manager | epics, stories and acceptance criteria | always |

## 4. How to fill in a template

The templates are [the project rules](project-rules.md), the files in [roles](roles/), [run-epic](run-epic.md), [sprint](sprint.md) and [monitor-production](monitor-production.md). Copy the wording exactly and change only the marks:

- `{{name}}` is a value from the table below.
- `{{#if a|b}} … {{else}} … {{/if}}` keeps the first part when any of the names holds, and otherwise the part after `else`, if there is one. An exclamation mark before a name means "does not hold". Blocks can be nested.
- Leave no empty line where a mark stood alone, and number the steps of a list again when some were left out.

A name in a condition holds when it is a role on the team, a value in `surfaces`, or one of these:

| Name | Holds when |
| --- | --- |
| `screens` | `surfaces` has `web`, `admin` or `mobile` |
| `design` | `product-designer` or `ux-designer` is on the team |
| `staged` | there is more than one environment |
| `sprints` | `sprint.days` is not 0 |
| `rtl` | `project.rtl` is true |
| `stores` | `surfaces` has `mobile` |
| `ios` | `surfaces` has `mobile` and `mobile.platforms` has `ios` |

| Value | What to write |
| --- | --- |
| `product`, `pitch`, `founder`, `domain`, `key` | From `project`. The pitch has no full stop at the end |
| `domain_description` | "Checks that what the product says and does is right for DOMAIN. Use on stories flagged domain." It stands in quotes, so escape any double quote in it |
| `languages` | `project.languages`, joined with "and" |
| `cloud` | `cloud`, or "not chosen yet" |
| `mobile_tech`, `mobile_rule`, `mobile_checks` | From the phone table below |
| `platforms` | "iPhone", "Android", or "iPhone and Android" |
| `env_list` | The environments, as in "dev, staging and production" |
| `env_first` | The first environment |
| `env_before_prod` | The one before production |
| `sprint_days` | `sprint.days` |
| `sprint_length` | "one week, weekend included" for 7, "two weeks, weekends included" for 14 |
| `agents` | Every specialist on the team, by file name, separated by commas |
| `builders` | In bold, those on the team of: backend-engineer, web-developer, mobile-developer, ai-engineer, data-engineer, devops-engineer, reliability-engineer |
| `infra_owner` | devops-engineer |
| `release_owner` | release-engineer, or devops-engineer |
| `monitoring_owner` | reliability-engineer, or devops-engineer |
| `events_owner` | data-engineer |
| `flow_owner` | ux-designer, or product-designer |
| `screen_owner` | ui-designer, or product-designer |
| `extra_checks` | Those that apply, or "none": `design` with a designer, `data` with product-analyst, `domain` with domain-expert, `security` with security-reviewer, and always `accept` |
| `ownership` | A table with Path, Owner and What it holds, from part 3 |
| `paths:ROLE` | The paths that role owns, from part 3 |

An owner who is not on the team is replaced as in part 3.

| `mobile.tech` | `mobile_tech` | `mobile_rule` | `mobile_checks` |
| --- | --- | --- | --- |
| `flutter` | Flutter | One Flutter codebase for every platform. Write platform code only where Flutter or a maintained package cannot do it. | `flutter analyze` and the tests |
| `react-native` | React Native | One React Native codebase in TypeScript for every platform. Write native modules only where no maintained package does the job. | the type check, the linter and the tests |
| `native` | native Swift and Kotlin | A separate native app for each platform: SwiftUI on iOS, Jetpack Compose on Android. Keep behaviour and wording the same on both, and share contracts, not code. | each platform's linter and tests |
| `kotlin-multiplatform` | Kotlin Multiplatform | Share logic in Kotlin Multiplatform. Follow the architect's ADR on whether the interface is shared or native on each platform. | the linter and the tests on every target |

## 5. What to write

| File | From |
| --- | --- |
| `CLAUDE.md` | [project rules](project-rules.md) |
| `.claude/agents/product-manager.md`, and one file for each role on the team | the file of the same name in [roles](roles/) |
| `.claude/skills/run-epic/SKILL.md` | [run-epic](run-epic.md) |
| `.claude/skills/sprint/SKILL.md`, unless `sprint.days` is 0 | [sprint](sprint.md) |
| `.claude/skills/monitor-production/SKILL.md`, with production-monitor only | [monitor-production](monitor-production.md) |
| `docs/team/TEAM.md` | part 6 |
| `docs/PARAMETERS.md`, when `parameters` is not empty | A table with Parameter, Value and Chosen by. Chosen by is "You", "Claude, at your request" or "Claude (assumed)". Say above it that the assumed ones should be checked first |
| `README.md` in each folder of part 3 except `.github/` | One line: what it holds, and its owner |

**When a file already exists,** never replace it silently. If only values changed, edit those lines. Otherwise show the founder the difference and ask. When a role leaves the team, ask before you delete its file.

## 6. The team page

`docs/team/TEAM.md` has, in this order:

1. A Mermaid flowchart from the founder to the product manager to one box for each group, listing its roles.
2. One paragraph: the founder decides scope, spending and production releases; the product manager runs one epic at a time; nobody approves their own work.
3. A table for each group: Role (linked to its file), Does, Works in ("read-only" if it owns no path), and Why it is on this team.
4. When a story counts as done: `qa` and `review` always, the extra checks on the stories that need them, the code merged, and the founder's acceptance of anything they can see or try. With sprints, also that `docs/sprints/PROGRESS.md` shows where the work stands and that `/sprint` updates it.
5. With more than one environment, how work reaches users, and that each production release needs the founder's separate approval.
6. The roles left out, and when to add each one. Leave out `product-designer` when there is a UX designer.
7. How to change the team: run `/startup-kickoff:team` again.

| Role | Group | Does | Why it is here | If left out, add it when |
| --- | --- | --- | --- | --- |
| product-designer: Product designer | Design | Flows, wording and screens | One person covers flows and screens | the first screens that customers will see |
| ux-designer: UX designer | Design | Flows, wording and states | Flows get their own owner | core role |
| ui-designer: UI designer | Design | Design system and screens | The visual system gets its own owner | core role |
| architect: Architect | Build | Plans, contracts and reviews | Core role | core role |
| backend-engineer: Backend engineer | Build | Logic, storage and APIs | Core role | core role |
| web-developer: Web developer | Build | Web interface | The project has a web interface | you add a web interface |
| mobile-developer: Mobile developer | Build | Phone app | The project has a phone app | you add a phone app |
| ai-engineer: AI engineer | Build | Prompts, models and evals | The product relies on an AI model | a feature depends on an AI model's answers |
| product-analyst: Product analyst | Data | Metrics and tracking plan | Decisions should rest on measured use | real users arrive and you need to choose between features |
| data-engineer: Data engineer | Data | Events and analytics store | Tracking and analysis need building | questions about usage become too heavy for the live database |
| devops-engineer: DevOps engineer | DevOps | Environments and pipeline | Environments and deployment need an owner | you need a second environment, or deploying by hand starts to hurt |
| release-engineer: Release engineer | DevOps | Moves releases to production | Releases need their own owner | releases reach app stores, or a bad release would cost customers |
| reliability-engineer: Reliability engineer | DevOps | Alerts, backups and recovery | Production has to be watched and recoverable | people depend on the product every day |
| qa-engineer: QA engineer | Check | Tests and verification | Core role | core role |
| domain-expert: Domain expert | Check | Is it right for the field? | Core role | core role |
| security-reviewer: Security reviewer | Check | Privacy, access and abuse | Core role | core role |
| production-monitor: Production monitor | After go-live | Daily bugs and ideas report | You asked for a watch after launch | the product is live |

## 7. Check your work

1. Search the files you wrote for `{{` and `}}`. There must be none.
2. Search them for each role that is not on the team. Only the last table of `docs/team/TEAM.md` may name one.
3. Check that every agent file starts with front matter whose `name` is its file name, and that the `Agent(…)` list of the product manager matches the files.
4. Check that every path has one owner, and that the owner is on the team.
