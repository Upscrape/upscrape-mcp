---
name: hiring-signals
description: Use when someone asks who a company is hiring, what jobs exist for a role in a city, whether a company is growing, what a competitor's open roles look like, or wants salary information from job postings. Covers company career pages and applicant tracking systems (Greenhouse, Ashby, Workday, SmartRecruiters), LinkedIn, plus the Foundit, Internshala, ZipRecruiter and Instahyre boards.
license: MIT
metadata:
  author: upscrape
  version: "0.7.2"
  homepage: https://upscrape.com
---

# Hiring signals

Turn open job postings into a read on what a company is actually spending money on.

Run each call with `upscrape_execute`, giving the capability id and the input listed in the references.

## Before you answer

Read the `upscrape-answer` skill when the request contains a judgement — cheapest, best, the same, compare, worth it — or is misspelled, vague or in a different unit from the data. It carries the matching, normalising and ranking rules this skill's own answer uses.

## Ask before you spend

One or two questions:

1. "Which company, or which role and city?" — a company name goes to its career page; a role goes to a broad search.
2. "How many roles do you want to see?" — default 10, max 50.

**Skip both when the request already names a company, a role and a city.** "A recruiter quoted me £195–280k for a sales role at Anthropic in London" is a one-posting pay question: the band itself identifies the posting, so asking "how many roles" wastes a turn. Run it.

## What this costs

| Call | Credits, as billed |
| --- | --- |
| Greenhouse board (`greenhouse.jobs.search`) | **1 credit per 25 results returned**, so a 25-role board is 1 and a 29-role board is **2**. `per_page` sets the page size (10, 25, 50 or 100) and is the reservation: `prepare` quoted 10→1, 25→1, 50→2, 100→4 |
| Greenhouse departments (`greenhouse.departments.list`) | 1 |
| Greenhouse one posting (`greenhouse.jobs.details`) | 1 |
| Ashby search (`ashby.jobs.search`) | **2** for `page_size: 10`, 10 for 50 — `describe` says 10 at its default input |
| Workday search (`workday.jobs.search`) | 1 a page, `limit` up to 10 |
| SmartRecruiters global search | 1 |
| Foundit search (`foundit.jobs.search`) | 1 a page, up to 20 rows |
| Internshala list (`internshala.jobs.list`) | 1 a call, up to 3 pages |
| ZipRecruiter search (`zip-recruiter.jobs.search`) | 1 a page |
| Instahyre search (`instahyre.jobs.search`) | 1 a page (20 results); a company's whole list (`instahyre.company.jobs.list`) reserves up to 10,000, 1 credit per 10 results |
| LinkedIn job search / company jobs | **5** for a 10-result read — `describe` says 15 at its default input |

`describe_capability` reports its default-input quote on all of these (its top-level number is not the cap; `max_credits_per_request` is); `upscrape_prepare` with your actual input quotes the bill. Price the call, not the capability: Ashby at 2 and LinkedIn at 5 are close enough that "LinkedIn is three times dearer" is no longer the reason to avoid it. The reason to prefer a public board is that it is the company's own list.

There is no spending gate, but keep a company sweep to two or three calls and say each time you go past one.

Quote the price with `upscrape_prepare` before the first paid call, and cap it with `max_credits`.

## Steps

1. Find the company's own board first: Greenhouse, Ashby, SmartRecruiters or Workday. Exact calls are in `references/boards.md`.
   **Ashby is not Greenhouse with a different host.** It has filters greenhouse does not — `query`, `location`, `team`, `workplace_type`, `has_salary`, `posted_after`, `page`, `max_pages` — and its `query` matches the **description**, not the title: a `query: "engineer"` page of 25 held six non-engineering roles that merely mention the word. Its `location` filter matches secondary locations too, so a San Francisco filter returned two US-remote rows. Filter, then read the titles yourself and count what you dropped. Rows are at `jobs`, its address key is `locality` (not `city`), and there is no `total_matches` — only `has_more`, so a count is a floor.
2. If the company has no board and a company-wide list is wanted, use `linkedin.company.jobs`.
3. For "who is hiring for X", use `linkedin.jobs.search`, `smart-recruiters.jobs.global-search`, `foundit.jobs.search`, `internshala.jobs.list`, `zip-recruiter.jobs.search` or `instahyre.jobs.search`. Which board answers which question is in `references/boards.md`: Foundit and Internshala cover India (Internshala mostly internships), ZipRecruiter follows the request's region, Instahyre is Indian tech roles. **A role-and-city question is worth two boards, not one** — they overlap maybe half, and the second one is 1 credit where LinkedIn is 5.
4. Read titles, locations, `published_at` and links. Greenhouse results come back alphabetical by title, not by date: sort them yourself. Group by function (engineering, sales, support) and count.
   **No city named?** Do not stall: take the company's headquarters city from the board rows, say you assumed it, and offer the other offices. A UK bank with UK-remote postings answers to London, not to a question.
   **Filter on the board, do not page through it.** `greenhouse.jobs.search` takes `location`, `departments`, `offices`, `query`, `published_after` and `published_before`, and the location filter is a case-insensitive substring applied **before pagination**. Anthropic's board carries `total_matches: 690`; adding `location: "London"` returned `total_matches: 47` in one page for **1 credit**. Paging 690 at 25 a time would have cost about 28. Ask for the city first, always. **Workday has no date at all** — its `posted_on` is a human string ("Posted Today", "Posted Yesterday"), so a Workday answer can rank freshness but not measure it; say that.
5. **Greenhouse pay is structured when the employer publishes it, and prose when they do not.** `greenhouse.jobs.details` takes `include_pay_transparency: true` (1 credit). If the employer opted in you get `pay_input_ranges[]` — `{currency_type, min_cents, max_cents, title, blurb}`. A London recruiter role came back `GBP 10500000–14500000` cents with `title: "Annual Salary:"`.
   **The `title` is a label, not the meaning; the `blurb` carries it.** Anthropic's AE posting returns `title: "Annual Salary:"` on a band whose `blurb` reads "For sales roles, the range provided is the role's On Target Earnings (OTE) range, meaning that the range includes both the sales commissions/sales bonuses target and annual base salary". Read the blurb, or you will report OTE as base — and that same conditional blurb is attached to non-sales postings too, where it means nothing. If they did not, the key is **absent entirely** and the band sits in the posting's own text: Monzo's two backend roles returned no `pay_input_ranges` while their description read "Senior Engineer (L50) £105,000 - £135,000". So: ask for the structured field, and when it is missing read the description before concluding the employer publishes nothing. Check the `title`: sales postings say **OTE**, and quoting an on-target band as base overstates it badly (one London AE role read £195k–£280k OTE).
6. **How to read a pay band out of a posting.** When the structured field is absent, the band is prose, and the sentence *before* the figure decides what it means. Measured wording from two London postings:
   - Monzo, Senior Backend Engineer: `Senior Engineer (L50) £105,000 - £135,000 + Incentive Awards` — a base band, with incentive awards named separately.
   - Anthropic, Account Executive: `For sales roles, the range provided is the role's On Target Earnings ("OTE") range… Annual Salary: £195,000 — £280,000 GBP`. **The label says "Annual Salary" and the sentence says OTE**, in the prose and in `pay_input_ranges[0].blurb`. If you quote the label you overstate base by the whole commission target — and the same conditional blurb appears on engineering postings, where it does not apply.
   **Name your comparator and find it with a filter, not a page scroll.** "Against an engineer" needs one named posting and its link. Greenhouse returns alphabetical by title, so page one of a 48-role board stops around "Manager…" and never reaches a Software Engineer: narrow with `query` or `departments` before you compare, cite the role and band you used, and say if a page went unread.
   **Comparing an OTE band with a salary band is not like-for-like, and the split is not published.** Say so, give both numbers, and compare floor to floor and ceiling to ceiling with the difference spelled out: £195k OTE floor against a £225k salary floor is not "£30k less pay", it is "the on-target floor sits below that base floor before commission". Never derive an implied base from an OTE band.
   Ignore the numbers that are not the band: a `£1,000 a year for books, training courses` perk and a `2025 Gender Pay Gap Report` were both inside the same posting. Take the currency symbol and the period word from the posting and never convert or annualise it yourself. When no band appears at all, say the posting doesn't publish one — do not infer it from the level.
7. **Salary comes from three places, and only one of them is free.** Ashby carries structured pay on the search row: `compensation.salary_summary` ("$207K - $285K"), `summary`, and `tiers[]` with `minimum`/`maximum`/`currency_code`/`interval`. **Read `tiers[]` before quoting `salary_summary` on a multi-location role:** one role with three geographic tiers came back summarised as "$165.4K - $285K", which is the lowest floor stitched to the highest ceiling across three different markets. Quote the tier for the place they asked about, or say the band is multi-market. Workday's search row has a `compensation` object that came back **empty** with `detail_status: "not_requested"` — it needs `workday.job.get` (1 credit) to fill. Greenhouse has no salary in the search response at all; use `greenhouse.jobs.details` (1 credit). Quote the range the posting states, with its currency and interval, and never annualise or convert it silently.

## Reading the answer

- A company board is the truth about that company. LinkedIn is a partial mirror and lags — and its own answer says so in a `coverage.limitations` block: search rows are *cards, not job details*, `has_more` is "a best-effort continuation… not… another result", and deduplication only applies within one call. Read that block before promising completeness, and reuse `company_id` and `next_start` instead of resolving the company twice.
- Count roles per department and say what the mix implies: six sales roles and no engineers is a different story from the reverse. Label that as a reading, not a fact.
- `published_at` matters more than the total: twenty roles posted this week is a signal, twenty from last year is not. There is no `posted_on` or `posted_at` field.

## When a source fails

- A call that answers with a pending `job_id` is not a failure: wait the `poll_after_ms` it gives (about ten seconds if none), then read `upscrape_get_job_result`. Never restart a run that is still going; paging a board with `page` is not a second search.
- One retry with a new operation key when the error says `retry_requires_new_operation_key`, then name the board that failed.
- Known dead ends, re-measured 14 December 2026: **Foundit, Internshala and ZipRecruiter all answer**, so do not refuse them. The narrow traps are: Internshala rejects `keywords` combined with `location` (send one or the other) and any non-zero `max_salary`; ZipRecruiter's `location` filter returns `total_found: 0` while the same query without one returns rows; Foundit returns HTML descriptions about 4 KB a row. The one genuinely dead call is `greenhouse.board.get`, which returns the company blurb, not jobs.
- Say what a credit count means on this account: billing reports `credits_charged: 0` with `settlement: "contract"`, so the honest line is "N credits at published rates, nothing deducted here", never "N credits charged".
- Greenhouse bills per 25 results returned: `per_page: 25` is the cheap read of a board up to 25 roles, and a 29-role board costs 2 whatever page size you ask for. Asking for 100 on a small board reserves 4 — price it with `prepare` first.
- **A fresh date is not proof of a new hire either.** Two Monzo backend roles were first published the same minute, fifteen days old, and both said "we're usually always hiring for Backend Engineers, so there's no closing date" — a standing requisition refreshed into looking new. Read the posting body for that sentence before you call anything growth.
- **Counting by team needs the `departments` filter, not `metadata`.** The per-row `metadata` entry that carries the careers-site department can be missing from every row on a board; the server-side `departments` filter worked where metadata did not. Use the filter and say how you grouped.
- **Board counts move during a day.** Anthropic's London filter read 47 in the morning and 48 by midday; quote the number with the time you read it rather than treating it as fixed.
- **Not every row is a single hire.** Program listings hide in a board: Anthropic's 47 London rows included three Fellows cohorts and an "[Expression of Interest]" research role, all of which stay open for months. Cut them and say you cut them — it moved its London count by about 9%.
- **An old `published_at` is not a vacancy.** Ashby boards carry postings first published in 2023 that are plainly reused, so treat a date older than ~90 days as a pipeline listing, not a live hire, and say where you drew the line. Greenhouse mixes vintages side by side in one list: one board carried postings from Nov 2025 to Dec 2026.
- A company with no Greenhouse, Ashby, Workday or SmartRecruiters board is not "not hiring". Say no public board was found and offer LinkedIn.

## How to answer

1. One sentence: what the hiring pattern suggests.
2. A table of roles: title, location, published date, link. Cap at 10 rows unless asked for more, and say how many more exist: a Greenhouse answer carries `total_matches` and `has_more`.
3. The receipts footer: **Checked** (boards and how many roles each), **Couldn't get**, **Cost**, **Next**.

## Never

- Never state a headcount, growth rate or salary that did not come from a posting.
- Never treat a company board as a full picture of hiring; contractors and internal moves do not appear.
- Never present one city's roles as the whole company.
