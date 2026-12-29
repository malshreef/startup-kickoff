# The Borrow Box team

![Team structure: the founder, the product manager, and 15 specialists](team.svg)

Alex is the founder and decides scope, spending and production releases. The product manager runs one epic at a time and directs the 15 specialists below. Nobody approves their own work: whoever builds a story is never the one who checks it.

## Who does what

### Design

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [UX designer](../../.claude/agents/ux-designer.md) | Flows, wording and states | `docs/design/ux/` | Flows get their own owner |
| [UI designer](../../.claude/agents/ui-designer.md) | Design system and screens | `docs/design/ui/` | The visual system gets its own owner |

### Build

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [Architect](../../.claude/agents/architect.md) | Plans, contracts and reviews | `docs/adr/`, `docs/architecture/`, `docs/contracts/` | Core role |
| [Backend engineer](../../.claude/agents/backend-engineer.md) | Logic, storage and APIs | `server/` | Core role |
| [Web developer](../../.claude/agents/web-developer.md) | Web interface | `apps/admin/` | The project has a web interface |
| [Flutter developer](../../.claude/agents/mobile-developer.md) | Phone app | `apps/mobile/` | The project has a phone app |

### Data

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [Product analyst](../../.claude/agents/product-analyst.md) | Metrics and tracking plan | `docs/data/` | Decisions should rest on measured use |
| [Data engineer](../../.claude/agents/data-engineer.md) | Events and analytics store | `data/` | Tracking and analysis need building |

### DevOps

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [DevOps engineer](../../.claude/agents/devops-engineer.md) | Environments and pipeline | `infra/`, `.github/` | Environments and deployment need an owner |
| [Release engineer](../../.claude/agents/release-engineer.md) | Moves releases to production | `docs/release/` | Releases need their own owner |
| [Reliability engineer](../../.claude/agents/reliability-engineer.md) | Alerts, backups and recovery | `infra/monitoring/`, `docs/runbooks/` | Production has to be watched and recoverable |

### Check

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [QA engineer](../../.claude/agents/qa-engineer.md) | Tests and verification | `tests/acceptance/`, `tests/fixtures/` | Core role |
| [Domain expert](../../.claude/agents/domain-expert.md) | Is it right for the field? | `docs/domain/` | Core role |
| [Security reviewer](../../.claude/agents/security-reviewer.md) | Privacy, access and abuse | read-only | Core role |

### After go-live

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [Production monitor](../../.claude/agents/production-monitor.md) | Daily bugs and ideas report | `docs/monitoring/` | You asked for a watch after launch |

## When a story counts as done

- `qa`: the tests pass and QA tried to break it
- `review`: the architect read the change
- `design`: the built screens match the design (only on stories that need it)
- `data`: the planned events arrive correctly (only on stories that need it)
- `domain`: the domain expert agrees it is right for peer-to-peer rental (only on stories that need it)
- `security`: no path exposes data or access (only on stories that need it)
- `accept`: you tried it and accepted it yourself (only on stories that need it)
- The code is merged into the main branch

Until then it is in review, however finished it looks.

## How you follow progress

Work runs in sprints of one week. `docs/sprints/PROGRESS.md` shows what is done, in progress, held up and waiting for you. Each sprint ends with a one-page report. Ask for either with `/sprint`.

## How work reaches users

Merging an epic sends it to dev/test. Each production release needs the founder's separate approval.

## Roles left out for now

| Role | Add it when |
| --- | --- |
| AI engineer | a feature depends on an AI model's answers |

## Change the team

Run `/startup-kickoff:team` again and say what changed. Files you edited by hand are never overwritten.
