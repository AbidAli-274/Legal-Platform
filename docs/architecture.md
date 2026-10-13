# Architecture

## Data flow

1. **Career links** - the careers page of each firm is located and stored as a `CareerLink`.
2. **Job listing pages** - pages that list openings are found from the careers page (`JobListingPage`).
3. **Job links** - the scraper opens each listing page and stores one `JobLink` per posting.
4. **Job details** - each job link is analysed into a `JobDetail` (title, seniority, practice area, city).
5. **Attorneys** - an `AttorneyPage` is found for each firm and split into `AttorneyContainer` cards,
   then each card's profile page is fetched.

Every step records progress with a status (`pending`, `in_progress`, `completed`, `failed`, `skipped`),
so a failed run can be resumed without redoing finished work.

## Scheduling

| Task | When | What it does |
| --- | --- | --- |
| `services.tasks.run_weekly_services` | Sundays 02:00 | Scrapes pending listing pages and records a `ServiceRun` |
| `services.tasks.cleanup_old_jobs` | 1st of the month 03:00 | Deletes job details and links older than 60 days |

Both can also be triggered through the `/weekly/` and `/cleanup/` endpoints.

## Permissions

Reading job details is public. Every other endpoint requires a staff user
(`services.decorators.IsAdminUser`) and a token from `/auth/login/`.
