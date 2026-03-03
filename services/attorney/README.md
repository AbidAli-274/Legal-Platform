# Attorney Scraper

This module discovers and scrapes attorney profiles from law firm websites. It uses a **3-stage pipeline**: find the firm’s attorney directory page, extract profile containers (and optionally fetch profile pages), then run rule-based extraction to create `Attorney` records in the database.

---

## How It Works

### Overview

1. **Stage 1** — Find the firm’s attorney directory URL and scrape it into **containers** (HTML snippets per attorney) stored as `AttorneyContainer` records. Optional: extract and store a best-guess name from each container (`extracted_name`).
2. **Stage 2** — For each container, extract a profile URL from its HTML, fetch the profile page, and save `profile_url` and `profile_page_html` on the container.
3. **Stage 3** — Run **rule-based extraction** (no LLM) on each container (using `profile_page_html` when present, otherwise container HTML). Create or update `Attorney` records and mark containers as completed.

All orchestration lives in `unified_attorney_service`; individual steps are in `steps/` and shared extraction in `extraction.py`.

### Stage 1: Directory discovery and container extraction

- **Step 1 — `AttorneyPageFindingStep`** (`step1_attorney_page_finding.py`): Finds the firm’s attorney/directory page (e.g. “Our People”, “Attorneys”) and saves it as an `AttorneyPage` for the firm.
- **Step 2 — `AttorneyExtractionStep`** (`step2_attorney_extraction.py`): Opens that page with Selenium, optionally handles pagination, and for each attorney card/link saves an `AttorneyContainer` (HTML snippet, optional `extracted_name`, link to `AttorneyPage`). No profile pages are fetched here.

Stage 1 is often run as a single unit: “find page + extract containers” (e.g. `run_stage1_containers`).

### Stage 2: Profile fetch

- **`ProfileFetchStep`** (`step2b_profile_fetch.py`): For each firm’s `AttorneyContainer`, extracts a profile URL from the container HTML, fetches that URL, and stores `profile_url` and `profile_page_html` on the container. Uses the shared `extraction` module (`extract_profile_url`, `fetch_page_html`, etc.).

### Stage 3: Rule-based extraction and Attorney save

- **`ContainerAnalysisStep`** (`step3_container_analysis.py`): For each pending container, runs rule-based extraction (shared `extraction` logic: `process_attorney`, `extract_name_from_container`, etc.) using `profile_page_html` when present, otherwise the container snippet. Creates or updates `Attorney` records and marks containers as completed.

### Data flow

- **AttorneyPage** → one per firm; stores the directory URL.
- **AttorneyContainer** → one per attorney card; stores `html_snippet`, optional `extracted_name`, then `profile_url` and `profile_page_html` after Stage 2.
- **Attorney** → final records created/updated in Stage 3 from container + profile data.

---

## How to Run the Scraper

You can run the pipeline **synchronously** (HTTP request blocks until done) or **asynchronously** (queue a Celery task and get a `task_id`). All endpoints require **admin** (or equivalent) authentication.

Base path for these endpoints: **`/services/`** (e.g. your app might be `https://your-domain.com/services/...`).

---

### Option 1: Run everything (all 3 stages) for one firm

**Async (Celery — recommended for production)**  
- **POST** `/services/single-firm/attorneys/`  
- Body: `{ "firm_id": 123 }`  
- Response: `{ "message": "...", "task_id": "<uuid>", "firm_id": 123 }`  
- Worker runs: Stage 1 → Stage 2 → Stage 3.

**Sync (blocking)**  
- **POST** `/services/attorney/all-steps/`  
- Body: `{ "firm_id": 123 }`  
- Response: full result payload after all steps complete.

---

### Option 2: Run by stage (one stage at a time)

**Stage 1 only** (find attorney page + extract containers to DB)

- **Async:** **POST** `/services/single-firm/attorneys/stage1/` with `{ "firm_id": 123 }`  
  - Queues `process_firm_attorneys_stage1_task`.
- **Sync:** **POST** `/services/attorney/stage1/` with `{ "firm_id": 123 }`  
  - Runs `run_stage1_containers(firm_id)` (Step 1 + Step 2).

**Stage 2 only** (profile URL extraction + profile HTML fetch)

- **Async:** **POST** `/services/single-firm/attorneys/stage2/` with `{ "firm_id": 123 }`  
  - Queues `process_firm_attorneys_stage2_task`.
- **Sync:** **POST** `/services/attorney/step2b/` with `{ "firm_id": 123 }`  
  - Runs `ProfileFetchStep` only.

**Stage 3 only** (rule-based extraction and Attorney save)

- **Async:** **POST** `/services/single-firm/attorneys/stage3/` with `{ "firm_id": 123 }`  
  - Queues `process_firm_attorneys_stage3_task`.
- **Sync:** **POST** `/services/attorney/step3-4/` with `{ "firm_id": 123 }`  
  - Runs `ContainerAnalysisStep` only.

---

### Option 3: Legacy step-by-step (individual steps)

- **POST** `/services/attorney/step1/` — Step 1 only (find attorney page).  
- **POST** `/services/attorney/step2/` — Step 2 only (extract containers; requires Step 1 done).  
- **POST** `/services/attorney/step2b/` — Stage 2 only (profile fetch).  
- **POST** `/services/attorney/step3-4/` — Stage 3 only (extract + save Attorney).  

All expect JSON body: `{ "firm_id": 123 }`.

---

### Batch and stats

- **POST** `/services/batch/attorneys/` — Queue full attorney processing for multiple firms (body may specify firm IDs or criteria; see `batch_attorney_service`).
- **POST** `/services/ranked/attorneys/` — Queue processing for firms by some ranking (see `RankedProcessAttorneysView`).
- **GET** `/services/attorneys/stats/` — Attorney processing statistics (e.g. counts, status).

---

## Requirements

- **Django** app with `firms` and `attorneys` apps (models: `Firm`, `AttorneyPage`, `AttorneyContainer`, `Attorney`).
- **Celery** (and broker, e.g. Redis) if you use async endpoints; run a worker that imports this app’s tasks.
- **Chrome/Chromium** and **ChromeDriver** for Selenium (Stage 1 and Step 2).
- **Python**: `selenium`, `beautifulsoup4`, `spacy` (e.g. `en_core_web_sm`), `nameparser`, and other deps in the project’s requirements.

---

## Quick reference: run the scraper

| Goal                         | Async (Celery)                          | Sync (blocking)                 |
|-----------------------------|------------------------------------------|----------------------------------|
| Full pipeline for one firm | POST `/services/single-firm/attorneys/`  | POST `/services/attorney/all-steps/` |
| Stage 1 only               | POST `/services/single-firm/attorneys/stage1/` | POST `/services/attorney/stage1/`   |
| Stage 2 only               | POST `/services/single-firm/attorneys/stage2/` | POST `/services/attorney/step2b/`   |
| Stage 3 only               | POST `/services/single-firm/attorneys/stage3/` | POST `/services/attorney/step3-4/`  |

Request body for all: `{ "firm_id": <id> }` (admin auth required).
