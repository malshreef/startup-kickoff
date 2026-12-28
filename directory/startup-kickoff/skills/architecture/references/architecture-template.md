# {Product}: architecture

Draft 0, {date}. It shows the direction, not the details. Everything marked as an assumption has to be checked before an epic builds on it.

## Direction

| Choice | Decision | Why |
| --- | --- | --- |
| Cloud and region | | |
| Shape | | |
| Main language and framework | | |
| Main database | | |
| Sign-in | | |

## The system

```mermaid
flowchart LR
    user([Customer]) --> app[Web or phone app]
    app --> api[Server]
    api --> db[(Database)]
    api --> ext[Outside service]
```

{One line for each part: what it does and what it does not do.}

## What happens in the main journey

1. {Follow one customer request through the parts above.}

## Data

| Data | Where it lives | Personal? | Kept for |
| --- | --- | --- | --- |

## Environments

{The environments from the team config, and how a change moves between them.}

## Cost

| Item | With no users | With {expected users} | Source and date |
| --- | --- | --- | --- |

## Assumptions to check

| Assumption | If it is wrong | Check before |
| --- | --- | --- |

## Not decided yet

- {What can safely wait, and until when.}
