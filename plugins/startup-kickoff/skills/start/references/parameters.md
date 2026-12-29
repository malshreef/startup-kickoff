# Project parameters

Record each one in the config under `parameters`, by the name in the first column:

```json
"parameters": {
  "cloud": { "value": "AWS, eu-central-1", "from": "founder" },
  "scale": { "value": "Under 1,000 users in the first year", "from": "assumed" }
}
```

`from` is `founder` (they answered), `delegated` (they said "you decide") or `assumed` (nobody asked them). When one answer settles another, such as Core settling `design` as none, record both as `founder` and don't ask twice. The settings that the generator uses go in their own fields too: `surfaces`, `mobile`, `team`, `environments`, `tracker`, `sprint`, `cloud`.

## Default mode: the main parameters

All of these are asked in default and detailed mode.

**Round 1, the product**

| Name | Question | Options to adapt | If assumed |
| --- | --- | --- | --- |
| `customer` | Who has this problem most, and what do they do today? | Two to four likely customers drawn from the idea | The customer who would pay soonest |
| `first_version` | What is the one thing the first version must do well? | Two to four candidates | The step without which the rest is useless |
| `surfaces` | What will people use? (several can be chosen) | Web app; phone app; admin site for staff; API | A web app that works on phones, unless the idea needs the device |
| `languages` | Which languages and market first? | Drawn from the idea and the founder's language | The founder's language and country, if known |

**Round 2, the team**

| Name | Question | Options | If assumed |
| --- | --- | --- | --- |
| `team_size` | How big should the agent team be? | See "Team sizes" below | Recommended |
| `mobile_tech` | Which technology for the phone app? (only with a phone app) | Flutter; React Native; native Swift and Kotlin; Kotlin Multiplatform | Flutter, or React Native when the web app uses React |
| `monitoring` | Should an agent check production every day after launch? | Yes; no | Yes when outside customers depend on it |
| `tracker` | Where should the work be tracked? | Files only; GitHub Issues; Jira; Jira and Confluence | Files only |

**Round 3, the platform**

| Name | Question | Options | If assumed |
| --- | --- | --- | --- |
| `cloud` | Where should it be hosted? | AWS; Google Cloud; Azure; a simpler platform such as Vercel, Supabase or Cloudflare | The simplest one that serves the first version in the right region |
| `shape` | What shape should the system have? | Serverless; one application in a container; managed platform | The one with the lowest cost at the expected scale |
| `environments` | How many environments? | Dev/test and production; production only; dev, staging and production | Dev/test and production |
| `budget` | Monthly hosting budget before there is income? | Close to zero; under $50; under $300; more | Close to zero |

**Team sizes**

| Choice | What it means in `team` |
| --- | --- |
| Recommended | You pick each group from the answers so far. Name the roles in the option's description, so the founder knows what they choose |
| Core | Product manager, architect, backend, a developer for each kind of screen, QA, domain expert, security reviewer. `design`, `devops` and `data` are `none` |
| Extended | Everything: `design`, `devops` and `data` are `full`. `design` stays `none` when there are no screens |
| Choose group by group | Ask round 5 next, also in default mode |

`monitoring` and `mobile_tech` are asked separately, whatever the size. Say that a bigger team uses more tokens on every story.

## Detailed mode: also ask these

**Round 4, the business**

| Name | Question | If assumed |
| --- | --- | --- |
| `evidence` | How do you know the problem is real? | A guess until someone talks to five customers |
| `out_of_scope` | What is deliberately not in the first version? Offer three things to cut | Everything the main journey works without |
| `business_model` | How will it make money, or how will you know it works? | The usual model in this field, marked as a guess |
| `deadline` | When do you want the first real user? | No fixed date |

**Round 5, team groups**

| Name | Question | Options | If assumed |
| --- | --- | --- | --- |
| `design` | Design and UX? | None; one product designer; a UX and a UI designer | One when customers see screens |
| `devops` | DevOps? | None; one DevOps engineer; DevOps, release and reliability engineers | One with two or more environments |
| `data` | Data? | None; a product analyst; an analyst and a data engineer | None until there are real users, unless data is the product |
| `ai` | Does a feature depend on an AI model's answers? | Yes; no | From the idea |

**Round 6, rules and limits**

| Name | Question | If assumed |
| --- | --- | --- |
| `personal_data` | Which personal, health, payment or children's data does it hold? | Name and contact details only |
| `regulation` | Is the field regulated, or are there contracts to respect? | Unknown. List it as an open question |
| `data_location` | Where must the data live? | The customers' region |
| `worst_failure` | What hurts most: lost data, downtime, wrong results, or a leak? | From the idea |

**Round 7, technical**

| Name | Question | If assumed |
| --- | --- | --- |
| `stack` | Which languages and frameworks do you know or prefer? | One widely used language for server and web |
| `sign_in` | How do people sign in? | Email with a one-time code |
| `integrations` | What must it connect to? | Only what the first version cannot work without |
| `scale` | How many users in the first year, and are there peaks? | Under 1,000, no sharp peaks |

**Round 8, progress and phone app**

| Name | Question | If assumed |
| --- | --- | --- |
| `sprint` | How long is a sprint? One week, two weeks, or no sprints. Each has a progress page and ends with a one-page report. → `sprint.days`: 7, 14 or 0 | One week, weekend included |
| `mobile_platforms` | iPhone, Android or both? (only with a phone app) | Both |
| `mobile_device` | Must it work offline or use the camera, location or notifications? (only with a phone app) | Only what the first version needs |
