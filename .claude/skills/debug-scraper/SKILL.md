---
name: debug-scraper
description: Debug a failing website scraper using saved HTML first and live runs only with permission.
---

# Debug a scraper

1. Identify the stage: careers link, listing page, job link extraction, job analysis, attorney page, containers, profile fetch.
2. Look up the record (`JobListingPage.error_message`/`processing_status`, `CareerLink.status`, `ServiceRun.error_message`).
3. Reproduce offline: load the stored HTML (`Source.html`, `AttorneyContainer.html_snippet`) into BeautifulSoup and test the selector or parser.
4. Check usual causes: cookie banner (`services/cookies/cookie_accept.py`), iframes, pagination, waits, changed markup.
5. Fix with a test fixture of saved HTML. Ask before running Selenium against a live site.
