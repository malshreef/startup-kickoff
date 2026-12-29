# The Tidy Clinic team

![Team structure: the founder, the product manager, and 6 specialists](team.svg)

Sam is the founder and decides scope, spending and production releases. The product manager runs one epic at a time and directs the 6 specialists below. Nobody approves their own work: whoever builds a story is never the one who checks it.

## Who does what

### Build

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [Architect](../../.claude/agents/architect.md) | Plans, contracts and reviews | `docs/adr/`, `docs/architecture/`, `docs/contracts/` | Core role |
| [Backend engineer](../../.claude/agents/backend-engineer.md) | Logic, storage and APIs | `server/`, `infra/`, `.github/`, `docs/release/` | Core role |
| [Web developer](../../.claude/agents/web-developer.md) | Web interface | `apps/web/` | The project has a web interface |

### Check

| Role | Does | Works in | Why it is on this team |
| --- | --- | --- | --- |
| [QA engineer](../../.claude/agents/qa-engineer.md) | Tests and verification | `tests/acceptance/`, `tests/fixtures/` | Core role |
| [Domain expert](../../.claude/agents/domain-expert.md) | Is it right for the field? | `docs/domain/` | Core role |
| [Security reviewer](../../.claude/agents/security-reviewer.md) | Privacy, access and abuse | read-only | Core role |

## When a story counts as done

- `qa`: the tests pass and QA tried to break it
- `review`: the architect read the change
- `domain`: the domain expert agrees it is right for clinic scheduling (only on stories that need it)
- `security`: no path exposes data or access (only on stories that need it)
- `accept`: you tried it and accepted it yourself (only on stories that need it)
- The code is merged into the main branch

Until then it is in review, however finished it looks.

## How you follow progress

Work runs in sprints of one week. `docs/sprints/PROGRESS.md` shows what is done, in progress, held up and waiting for you. Each sprint ends with a one-page report. Ask for either with `/sprint`.

## Roles left out for now

| Role | Add it when |
| --- | --- |
| Product designer | the first screens that customers will see |
| Mobile developer | you add a phone app |
| AI engineer | a feature depends on an AI model's answers |
| Product analyst | real users arrive and you need to choose between features |
| Data engineer | questions about usage become too heavy for the live database |
| DevOps engineer | you need a second environment, or deploying by hand starts to hurt |
| Release engineer | releases reach app stores, or a bad release would cost customers |
| Reliability engineer | people depend on the product every day |
| Production monitor | the product is live |

## Change the team

Run `/startup-kickoff:team` again and say what changed. Files you edited by hand are never overwritten.
