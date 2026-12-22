---
name: market-trends
description: Use when someone asks what is trending right now, what people are searching for around a topic, which way interest is moving, which roles or skills employers are hiring for, what launched this week, or wants a weekly market or category briefing. Covers Google Trends, Product Hunt and Foundit's hiring trends.
license: MIT
metadata:
  author: upscrape
  version: "0.8.0"
  homepage: https://upscrape.com
---

# Market trends

Answer "what is moving" with the specific signal behind it: a trending list, rising search queries, a direction of interest over time, new launches — or **what employers are hiring for**, which is the one demand signal here that is not search volume.

Run each call with `upscrape_execute`, using the inputs below. Price it first with `upscrape_prepare`. Every Trends call is 5 credits flat and every Product Hunt call is 1 — the measured shapes are in `references/sources.md`.

## Before you answer

Read the `upscrape-answer` skill when the request contains a judgement — cheapest, best, the same, compare, worth it — or is misspelled, vague or in a different unit from the data. It carries the matching, normalising and ranking rules this skill's own answer uses.

## Ask before you spend

1. "Which country, and which topic?" — country drives the trending list; a topic makes the related-query and interest views useful.
2. "Now, or over the year?" — the daily list is today; interest over time is either the last 12 months or the last 5 years, nothing else. Skip both questions when the request already answers them.

## What this costs

| Call | Credits |
| --- | --- |
| Daily trending searches for one country | 5 |
| Related and rising queries for a term | 5 |
| Interest over time for one or two terms | 5 |
| Trending roles for a country (`foundit.jobs.trending`) | **1** |
| Trending skills for a country (`foundit.skills.trending`) | **1** |
| Product Hunt leaderboard | 1 |
| Product Hunt search | 1 |
| A one-page web read to check a claim (`web.search`, `web.markdown`) | **1** |

A briefing (trending, related, interest, launches) is 16 credits. Say so, and offer the one-call version (5) if they only want "what is hot today". **A hiring-angle briefing is much cheaper**: `foundit.skills.trending` + `foundit.jobs.trending` + a Product Hunt page is **3 credits**, and it answers "what skills are in demand" better than search volume does. Under a tight budget, drop in this order: launches, related queries, interest — and say what you dropped.

## Steps: hiring demand, 1 credit a call (re-measured 14 Dec 2026)

Search volume says what people look for; job postings say what employers will pay for. Two 1-credit Foundit
calls carry that, and they are the cheapest real signals in this skill.

- `foundit.skills.trending` with `{"country": "in", "limit": 5}` returns `data.skills[]` — a bare list of
  strings, and **the source's own quoting survives into the array**: one read came back
  `["Refer to the Job Description", "Customer Service", "\"Phone Banking\"", "\"Retail Banking\""]`. Strip
  the quotes before counting, and drop the non-skill ("Refer to the Job Description"), then say you dropped it.
- `foundit.jobs.trending` with `{"country": "in", "limit": 5}` returns `data.jobs[]` of role postings
  (`title`, `company`, `location`, `apply_url`, and the full `description` as HTML), not an aggregate — so it is
  evidence of what is being advertised, not a ranking. Count titles per function yourself and say the count.
- `country` is a two-letter code here (`in`, `gb`), unlike Trends' `geo`/`country` split. A wrong code is
  rejected rather than defaulted.
- For a claim that needs checking — "everyone is hiring for X" — one `web.search` (1 credit) is a cheaper
  reality check than a 5-credit Trends call.

Then continue with the Trends steps below when search interest is what they actually asked about.

## Steps

1. Country comes as a two-letter code, and the field name differs by capability: `country` for the daily trending list (`{"country": "GB"}`, optional `region`), `geo` for related queries and interest over time (`{"geo": "GB"}`). Passing the wrong one is rejected, and leaving `geo` out searches worldwide.
2. Trending: `google_trends.trending.daily` returns 10 items with `title`, `approx_traffic` (a band such as `200+`), `approx_traffic_min` (the same figure as a number) and `news_items[]` with source and link. Rows sit at `data.items`; read them with `collection_path: "/items"`. The envelope's `coverage` block names the source, says `order: "source"` and `traffic_basis: "approximate_traffic_band"` — reuse that wording instead of claiming a ranking. `approx_traffic_min` is safe to sort by and not safe to quote as a volume. The order is the source's own, and a title can arrive as a fragment (a bare "10" was one real value): quote it as the source wrote it and do not tidy it into a headline. For a volume-ranked list, `google_trends.trending.list` takes `hours` (4, 24, 48, 168) and a `limit` up to 500, also 5 credits.
3. Rising queries: `google_trends.related.queries` with `term`, `geo` and `ranking: "rising"` shows what is climbing around one term; `limit` is capped at 25 and `period` takes the same two windows. Rows come back at `data.results`; read them with `collection_path: "/results"`. Each row carries `query`, `value`, `ranking` and `formatted_value`, and **`breakout` is not a fast-mover flag in either direction**: one UK run had `false` on all 14 rising rows including one at `+550%`, and a US run had `true` on three mid-sized rows and `false` on one at `+4,400%`. Ignore it. Rank by `value`, and **do not quote `formatted_value`**: it is locale-formatted, so `value: 4850` renders `"+ 4.850 %"` — a dotted thousands separator and a spaced percent that an English reader reads as +4.85%. Format the integer yourself (`+4,850%`) and say the number is a percent change. **Half a rising list can be off-term.** A US `raising` run for "running shoes" returned 13 rows of which 6 were generic shopping queries — `best pizza recipe`, `best office chair`, `solar panels`. Keep the rows that name the term or its brands, count what you dropped, and say you dropped it; a relative index of 11,100 for pizza is not a running-shoe signal.
Also note what `value` means depends on `ranking`: on `rising` it is a **percent change** (`550` = `+550%`), while on `top` it is relative interest. Never put the two in one column without saying which.
4. Direction: `google_trends.interest.over_time` compares **two** terms at most (the schema's `maxItems` is 2; a third is rejected), not five. `period` accepts only `today 12-m` or `today 5-y`; anything else is rejected, so say "the last 12 months" rather than inventing a range. A 12-month request returned **53 weekly buckets**; each row has `time` (Unix), `formatted_time`, `values` per term in the order you passed them, and `has_data` per term. **The last bucket carries `is_partial: true`** — the week in progress — so do not call a direction from it. `language` comes back `en-US` even for `geo: "GB"`: it is the interface language, not the market. The series is indexed to its own peak at 100, which means "its best week", never a volume, and two separate calls never share a scale.
5. Launches: `producthunt.leaderboard` with `period: "daily"` or `"weekly"` returns rows at `data.launches` with `rank`, `name`, `tagline`, `url`, `scheduled_at` and a nested `product`. **Check its `date` field, and know what it is for each period**: a daily leaderboard requested on 10 Dec returned `date: "2026-12-09"` — the last completed day, since the site's day ends at midnight Pacific — while `weekly` returned `date: "2026-50"`, a week number, with the envelope's `url` naming the week. Use `scheduled_at` on the rows when you need a date, and say which day or week you are quoting.
   `producthunt.search` finds a phrase or a category and returns `id`, `name`, `slug`, `tagline`, `url`, `logo_url` at `data.products` — **and no date of any kind**, so it cannot answer "what launched lately". Only the leaderboard carries `scheduled_at`. If they asked about recent launches, read the leaderboard; use search to find an older product by name.

## Reading the answer

- **The daily trending list is national news, and usually noise for a category.** Ten US items in one run were a hurricane, a cricket match and two celebrity deaths; none touched the category. Run it when they asked what the country is looking at, and skip it in a category briefing unless it lands.
- Trending traffic is an approximation from the source, not a measured count. Say "approximate" and, where you need a sort key, use `approx_traffic_min` without quoting it as volume.
- **There is no launch source for physical products here.** Product Hunt is software, so a briefing on shoes, food or hardware can only say "nothing on Product Hunt", which is not the same as "nothing launched". Do not report it as no news; say the skill has no feed for that category and name what would be needed.
- A regional split exists as its own call: `google_trends.interest.by_region` (5 credits), and it takes **`term`, singular** — not `terms`. One `geo: "GB"` run for "heat pumps" returned four rows at `results` with `geo_code` (`GB-ENG`, `GB-WLS`, `GB-SCT`), `geo_name`, `has_data` and `value` indexed to the top region (England 100, Wales 90, Scotland 76). Use it rather than implying a split from a country total, and note that a missing region comes back with `has_data: false` rather than a zero.
- **`language` is a request field and it moves the labels.** Left alone it comes back `en-US` whatever the `geo`; set `language: "de"` for a German market and every `formatted_time` turns German ("29. Nov. – 5. Dez. 2026"). Either translate the labels yourself or set the language to match the market, and say which.
- **In a non-English market, pick the term deliberately.** German "electric bikes" is `e-bike` (index 20) or `elektrofahrrad` (index 2) — a tenfold gap between two spellings of the same idea. Put both in one call when they fit under the two-term limit, use the dominant local term, and name the term you used in the answer.
- **No Trends row carries a URL.** `url` comes back null on interest and related rows; only the daily trending envelope has a `coverage.source_url`. So any `trends.google.com/trends/explore?date=today 12-m&geo=GB&q=…` link in your answer is one you built, not one you were given — say "link" plainly rather than "source link", or leave the column out.
- Turning a series into a direction is your method, so state it — and **give two comparisons, because they answer two questions**. Drop the partial final bucket. *Momentum* is the mean of the last four complete buckets against the four before them; *the year* is the same last four against the first four of the window. On German "e-bike" those two disagreed: momentum −40% in eight weeks while the year read only −8%, which is the difference between "falling now" and "slightly down on a year ago". Reporting one and not the other is how a briefing ends up wrong in the direction it matters.
- A series can peak out of season, and that is a finding: UK "heat pumps" peaked in late June. Say so instead of smoothing it away.
- Related queries show relative interest, not volume. A high value means "more than the others here", nothing more.
- Interest over time is indexed 0–100 within the request. Never compare two separate requests as if they share a scale; put the terms in one call.
- Product Hunt rank is votes and ordering from the source. Report the rank as given.

## When a source fails

- A call that answers with a pending `job_id` is not a failure: wait the `poll_after_ms` it gives (about ten seconds if none), then read `upscrape_get_job_result`. Never restart a run that is still going.
- One retry with a new operation key when the error asks for one, then name the source that failed.
- A country with no trending data is a real answer: say the source returned nothing for that country today.
- Trends data is sampled and can lag or omit small-volume terms. Say when a query comes back empty that the source has no data, not that nobody searches it.

## How to answer

1. One sentence of substance: the pattern, not a list.
2. A table: item, the number that matters (approx traffic, index, rank), and the link.
3. The receipts footer: **Checked** (which source, which country, when), **Couldn't get**, **Cost** (price times units; say so when the account settles at 0), **Next** (one offer: watch a term weekly, or dig into the top mover).

## Never

- Never convert an index into a search volume or a currency figure.
- Never rank launches by your own judgement and present it as theirs.
- Never merge trending searches from two countries into one list.
