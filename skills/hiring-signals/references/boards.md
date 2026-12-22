# Hiring signals: exact calls

First measured live on 10 December 2026; later re-measurements are dated inline. Costs are what the reply's billing block
said and what `prepare` quoted, not what `describe_capability` advertises.

| Source | Capability | Input | Billed | What came back |
| --- | --- | --- | --- | --- |
| Greenhouse | `greenhouse.jobs.search` | `{"board": "discord", "per_page": 50}` | **2** (29 results = 2 × 25) |
| Greenhouse, filtered | `greenhouse.jobs.search` | `{"board": "anthropic", "location": "London", "per_page": 25}` | **1** — `total_matches: 47` of 690, filter applied before pagination |
| Greenhouse pay | `greenhouse.jobs.details` | `{"board": "anthropic", "job_id": "5471100008", "include_pay_transparency": true}` | **1** — adds `pay_input_ranges[]` when the employer opted in; absent for Monzo, whose band is in the description |
| Greenhouse pay, sales | same | `{"board": "anthropic", "job_id": "5499991008", ...}` | **1** — `title: "Annual Salary:"` but `blurb` says On Target Earnings; `min_cents` 19500000, `max_cents` 28000000 | 0.13s. Rows at `data.jobs`; `title`, `location`, `absolute_url`, `company_name`, `published_at`, `updated_at`, `remote`, `remote_basis`, `requisition_id`, `metadata[]`; envelope has `has_more` |
| Greenhouse departments | `greenhouse.departments.list` | `{"board": "discord"}` | 1 | per-department counts; the per-row `metadata` entry "Careers Site Department" comes back with **no value**, so this is how you count by team |
| Greenhouse one posting | `greenhouse.jobs.details` | job id | 1 | the full posting, including stated pay where the company publishes it |
| Ashby | `ashby.jobs.search` | `{"board_slug": "openai", "page_size": 10}` | **2** | 0.5s. Rows at `jobs`: `title`, `apply_url`, `address{locality, region, country}`, `compensation{salary_summary, summary, tiers[], components[]}`. Filters: `query`, `location`, `team`, `workplace_type`, `has_salary`, `posted_after`, `page`, `max_pages`. No `total_matches` |
| Workday | `workday.jobs.search` | `{"board_url": "https://nvidia.wd5.myworkdayjobs.com/NVIDIAExternalCareerSite", "limit": 10}` | 1 | 2.2s. Rows at `data.items`: `title`, `location`, `url`, `external_path`, `posted_on` ("Posted Today"), `remote`, `compensation: {}`, `detail_status: "not_requested"` |
| SmartRecruiters | `smart-recruiters.jobs.global-search` | `{"query": "product manager"}` | 1 | dozens of roles across companies; filter on the `company` field |
| LinkedIn company | `linkedin.company.jobs` | `{"company_name": "Stripe", "limit": 10}` | **5** | 2.7s. `company_id`, `count`, `coverage.limitations[]`, `next_start`; rows are public **cards**, not details |
| Foundit | `foundit.jobs.search` | `{"query": "data engineer", "location": "Bengaluru", "limit": 5}` | **1** | re-measured 14 Dec 2026: completed in 2.5s. Rows at `data.jobs`: `title`, `company`, `location` ("Bengaluru / Bangalore"), `employment_type`, `posted_date` (ISO 8601), `remote`, `url`, `job_id`, and the whole `description` as **HTML** (`<strong>Introduction<br/><br/></strong>…`). `remote` came back as the **string** `"False"`, not a boolean |
| Internshala | `internshala.jobs.list` | `{"keywords": "data", "max_results": 5}` | **1** | 14 Dec 2026: the India internship board. Rows at `data.records` carry `employment_type: "internship"`, `stipend` as prose ("₹ 5,000 - 10,000 /month", "Unpaid"), `location` ("Bhopal", "Work from home"), `posted_age` ("2 days ago", sometimes absent), `title`, `company`, `url`. Envelope: `page`, `pages_fetched`, `has_more` |
| ZipRecruiter | `zip-recruiter.jobs.search` | `{"query": "python developer", "limit": 5}` | **1** | 14 Dec 2026: rows at `data.jobs` with `title`, `company`, `location`, `posted_at` ("09 Dec"), `url`, plain-text `description`; envelope carries `total_found`. Rows came back from **ziprecruiter.in** — the board follows the request's region, so say which country you got |
| Instahyre | `instahyre.jobs.search` | `{"skills": ["backend"], "limit": 5}` | **1** a page | Indian tech roles; filter by `skills` (array), `years`, `location` — a free-text `keyword` or `query` is rejected at execute ("keyword is not supported by the public search; use skills"). 1 credit per 20 results; `instahyre.company.jobs.list` reserves up to 10,000 (1 credit per 10 results), `instahyre.industries.list` and `instahyre.locations.list` (1 each) are the facet lists |

## Costs, as quoted rather than as described

| Capability | `describe_capability` | `prepare` |
| --- | --- | --- |
| `greenhouse.jobs.search` | 1 (per page) | **charged per 25 results returned**: `per_page` 10→1, 25→1, 50→2, 100→4 reserved; a 29-role board bills 2 |
| `ashby.jobs.search` | 10 | **2** for `page_size: 10`, 3 for 25 with filters, 10 for 50 |
| `workday.jobs.search` | 1 (per page) | 1 for `limit: 10` |
| `smart-recruiters.jobs.global-search` | 1 | 1 |
| `linkedin.jobs.search` | 15 | **5** for `limit: 10` |
| `linkedin.company.jobs` | 15 | **5** for `limit: 10` |
| `foundit.jobs.search` | 1 | 1 |
| `internshala.jobs.list` | 1 (ceiling 10) | 1 |
| `zip-recruiter.jobs.search` | 1 | 1 |
| `instahyre.jobs.search` | 1 | 1 |

The old note in this folder priced Ashby at 10 and LinkedIn at 15 flat. Both are
ceilings. At the real prices a LinkedIn read is the same order of cost as an
Ashby read, so the argument for a public board is that it is the company's own
list — not that LinkedIn is three times dearer.

## Salary: where it actually lives

| Source | On the search row? | How to get it |
| --- | --- | --- |
| Ashby | **yes** — `compensation.salary_summary` ("$207K - $285K"), `summary` ("$207K – $285K • Offers Equity"), `tiers[]` with `minimum`, `maximum`, `currency_code`, `interval` | nothing extra |
| Workday | no — `compensation: {}` with `detail_status: "not_requested"` | `workday.job.get`, 1 credit |
| Greenhouse | no | `greenhouse.jobs.details`, 1 credit |
| LinkedIn | no — cards carry no pay | `linkedin.job.get`, 5 credits |

Quote the stated range with its currency and interval. Do not annualise an
hourly rate, do not convert a currency, and do not average ranges across
postings — three different ranges are three different roles.

## Payload size

Ashby rows carry the full description, about 7 KB each: a 25-row page is **187 KB** against a 24 KB preview, so the first answer truncates at about three rows. Read it back with `format: "json_chunk"` and walk `next_byte_offset`, and note that `collection_path` + `fields` is rejected (`invalid_input`) on this result shape. Budget the free read-back, not a second paid page.

## Fields that mislead

- **Workday's `posted_on` is not a date.** "Posted Today", "Posted Yesterday" are
  strings. Rank on them if you must, never compute days from them.
- **Greenhouse returns alphabetical by title**, not by recency. Sort on
  `published_at` yourself, or bound with `published_after` / `published_before` (both
  `YYYY-MM-DD` or RFC3339, inclusive). `location`, `departments` and `offices` filter
  the board server-side before pagination, so use them before you page.
- **LinkedIn returns cards, not details.** Its own `coverage.limitations` says
  the rows are "public result cards, not complete job details", that `has_more`
  means "a best-effort continuation is available, not that another result is
  guaranteed", and that deduplication applies within one call only. Reuse
  `company_id` and `next_start` rather than resolving the company again.
- Greenhouse's `remote_basis` can be `"unavailable"` while `remote` is `false`:
  that is "not stated", not "on-site".

## Finding a board

- Greenhouse slug is usually the company's, from `boards.greenhouse.io/<slug>`.
- `ashby.company-board-discovery` (1 credit) finds an Ashby slug.
- `workday.career_sites.discover` (1 a page) finds the `board_url`, which must
  include the site name after the tenant host.
- `smart-recruiters.jobs.search` with only a company name returned zero roles for
  a company that was hiring; use `smart-recruiters.jobs.global-search` with
  keywords and filter on `company`.

## Dead ends, measured

This table read "Foundit never recovers / ZipRecruiter's location filter returns zero / Internshala rejects
locations" until 14 December 2026, and the first and third of those were wrong: all three sources answer, and
the limitation is narrower than the sentence said.

| Source | Behaviour, measured 14 Dec 2026 |
| --- | --- |
| Foundit | **works.** `{"query": "data engineer", "location": "Bengaluru", "limit": 5}` returned 5 rows for 1 credit in 2.5s, `posted_date` in ISO 8601. Its descriptions are HTML and about 4 KB a row, so a page of 20 is a large answer: read fewer rows, or read it back in chunks |
| Internshala | **works, but not with a location.** `keywords` and `location` cannot be combined — the call fails `invalid_input` when both are sent. `max_salary` must be omitted or 0 (any other value is rejected); `min_salary` accepts only its listed tiers. It is largely an **internship** board: expect `employment_type: "internship"` and a stipend string, not a salary |
| ZipRecruiter | **works without a location.** With `location: "Austin, TX"` it returned `total_found: 0` and `jobs: null`; the same query without one returned rows — so the location filter is still the dead part, not the source |
| `greenhouse.board.get` | returns the company blurb, **not** jobs |

Also present and cheap if a question needs them: `internshala.company.salaries_perks` (1, needs the company's Internshala `url`) and `instahyre.company.get` (2) for a company view.
