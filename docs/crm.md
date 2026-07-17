# CRM

The `crm` app tracks the companies and people the team talks to, the deals in
progress, and the follow-up activities. Everything is admin-only and lives under `/crm/api/`.

## Records

| Model | Purpose |
| --- | --- |
| `Company` | An organisation; can point at a scraped `Firm` |
| `Contact` | A person, optionally at a company |
| `Deal` | An opportunity with an amount and a pipeline stage |
| `DealStageChange` | History of every stage move |
| `Activity` | A call, email, meeting, note or task linked to a company, contact or deal |
| `Tag` | Free-form labels for companies and contacts |

## Pipeline

Stages and the probability used for the weighted value:

`lead` 10% -> `qualified` 25% -> `proposal` 50% -> `negotiation` 75% -> `won` 100% / `lost` 0%.

A deal's stage cannot be set through create or update. Use
`POST /crm/api/deals/<id>/move/` with `{"stage": "...", "note": "..."}` so the move
is recorded with who made it. `GET /crm/api/deals/pipeline/` returns counts and totals per stage.

## Endpoints

- `/crm/api/companies/` (+ `/<id>/contacts/`, `/<id>/deals/`)
- `/crm/api/contacts/`
- `/crm/api/deals/` (+ `/<id>/move/`, `/pipeline/`)
- `/crm/api/activities/` (+ `/<id>/complete/`)
- `/crm/api/tags/`

All lists support `?search=`, `?ordering=` and the filters defined in `crm/api/filters/`.
