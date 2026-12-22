---
name: property-market
description: Use when someone asks what homes cost in a US city or neighbourhood, wants rents, for-sale prices, recent sold prices, or a read on whether a market is expensive or moving. Covers Zillow rental communities and for-sale listings, and Redfin for-sale, sold prices and quarterly market trends.
license: MIT
metadata:
  author: upscrape
  version: "0.5.0"
  homepage: https://upscrape.com
---

# Property market

Answer what homes cost in a place, how many are listed, and what the range looks like — with the asking prices, not guesses. **Which of the two sources answers which question matters:** Zillow has rentals, radius and boundary searches and is the faster read of what is listed today; Redfin has **sold prices with dates** and **published market trends**, which is the only part of this package that can say whether a market is moving.

Run each call with `upscrape_execute`, using the inputs below. Price it first with `upscrape_prepare`.

## Before you answer

Read `references/sources.md` for the measured shapes, fields, timings and traps of each call. Read the `upscrape-answer` skill when the request contains a judgement — cheapest, best, the same, compare, worth it — or is misspelled, vague or in a different unit from the data. It carries the matching, normalising and ranking rules this skill's own answer uses.

## Ask before you spend

1. "Which market, and renting or buying?" — a US city or neighbourhood. Zillow is US only; say so for anywhere else and stop.
2. "Any budget or size in mind?" — optional, and it narrows **your read**, not the search: the search takes `query`, `page` and `max_results`, nothing else. **There is no price, beds or property-type filter at all.** When a budget is the whole question ("under $400k"), say that out loud before you start: you are going to read cards and filter them yourself, the ordering is not by price, and 36 cards is 0.75% of a city of 4,776. Ask whether they want the ceiling raised (each page is 1 credit) rather than quietly sampling a fraction and calling it the answer. When someone asks for 3-bed homes, read `beds` off the cards and page until you have enough of them, saying how many you had to look at.

   **"3-bed" means exactly 3** unless they say "3 or more". The difference is large: one real page of Austin was mostly 4-bed and 5-bed cards, so treating 3 as "3+" would have moved the quoted range from $312,000–$539,900 to over $1,000,000. Skip both questions when the request already answers them.

## What this costs

Every Zillow call here is 1 credit: resolve a place, rent search, for-sale search, radius search, polygon search. A place plus one for-sale page is 2 credits; one page is 12 cards and `max_results` cannot exceed 12, so a size-filtered answer costs a credit a page.

**Redfin is 1 credit a call too, and its pages are 350 homes, not 12** — `redfin.search.listings`, `redfin.listings.sold`, `redfin.listings.for_rent` and `redfin.market.trends` all bill 1. So a sold-price read plus a trend read for the market and one page of listings is 3 credits and covers what Zillow cannot say at any price. Redfin's listings need a numeric `region_id` (Seattle is `16163`, Austin `30818`); `redfin.market.trends` takes the plain region name and returns that id, which is the cheapest way to get one — and `redfin.agent.profile` is the only expensive call here at 5.

There is no spending gate, but there is a ceiling: **three pages — four credits — unless the person asks for more**, and say each time you go past one page ("page 2, another credit").

The cost is mostly time, and it varies wildly: measured on 10 December 2026, a place lookup took 1.7–3.0s, a for-sale page 1.9–10.8s, a rentals page 2.5s, a third page 21.8s, a radius read 21.8s. Do not predict the wait from the page number — later pages are sometimes the fastest and sometimes four times the first.

## Steps

1. Resolve the place first: `zillow.location.suggest` with `{"query": "Austin, TX"}` (optional `max_results`, 1–12, default 10) returns the suggestion Zillow itself uses, with `city`, `state`, `id`, `latitude`, `longitude`. Use its `display_name` in the next call so the market is unambiguous — it comes back without the comma, as "Austin TX" — and **use its `latitude`/`longitude`, not a city-centre coordinate you remember**, if you go on to a radius search: the two differ by about two miles here.
2. Rentals: `zillow.listings.rent` with `{"query": "Austin, TX"}` returns apartment **communities** at `listings`, each with `name`, `address`, `city`, `zip`, `currency`, `url`, `latitude`, `longitude`, `availability_count`, `min_rent`, `max_rent` **and `unit_types` — a list of `{beds, rent}` plans, which is the only field that answers a bedroom question.** The envelope carries `total_count`, `has_more`, `next_page`, `start_page`, `end_page`, `pages_fetched`.

   **`min_rent`–`max_rent` is the whole community, not the bedrooms asked for.** Measured 10 December 2026: MAA Canyon Creek said $953–$1,963 while its plans were 1-bed, 2-bed and 3-bed; quoting $953 as "a two-bed rent" is simply wrong. Read `unit_types` and quote the `rent` where `beds` matches, per community, then give the range across communities. On the same 12 communities the 2-bed plan rents ran $1,167–$3,272 with a median near $1,908. Where the community's own min/max contradicts its plans — Lirica stated max $2,744 with a $2,971 two-bed — trust the plan and do not print the contradiction as if it were data.

   **Zillow carries no price history** — one read is one snapshot, so Zillow alone says "this is today's asking rents, not a trend". For a direction, use `redfin.market.trends` (step 7): it is published data with periods, not an inference from a range.
3. For sale: `zillow.search.listings` with `query`, `page` and `max_results` (12 is both the default and the hard maximum — asking for 30 silently returns 12) returns cards at `results[0].data.listings`, each with `price`, `beds`, `area_sqft`, `address`, `status`, `currency`, `url`. There is no `baths` field — do not print one. The envelope carries `total_count` (the size of the whole market), `has_more` and `next_page`: twelve cards is one page of a four-thousand-listing city, so say which number you are quoting. Rentals and for-sale are separate capabilities with separate shapes; never swap one for the other.
4. A radius instead of a market name: `zillow.spatial.by_coordinates` with `latitude` and `longitude` plus `radius_miles` (5 by default, up to 100) returns homes each with `distance_miles` and a nested `listing` object. Say the radius you used, and sanity-check the prices before quoting a range: one real row came back as `"price": 150` for a four-bedroom house, which is a data error, not a bargain.
5. A custom area: `zillow.spatial.by_polygon` with the boundary returns homes inside it, each with distance from its centre.
6. If a call comes back without data, read it again with `upscrape_get_job_result` before re-running. Zillow calls are slow and often finish after the first response.
7. **What homes actually sold for, and which way the market is going — Redfin, 1 credit each.**
   - `redfin.market.trends` with `{"region": "Austin, TX", "metric": "median_sale_price"}` returns `rows[]` of `{period_start, period_end, value, change_pct, metrics{}}`, plus `dataset`, `frequency`, `last_updated`, `currency`, `change_basis` and **`region_id`** — the id the listing calls need. Measured 14 December 2026 on Austin: `value` 520,229 with `change_pct` −0.91 over a rolling three-month window ending 2026-11-30, `dataset: monthly_top_50_cities`, `last_updated` 2026-12-03. Its `metrics` object carried **53 further series** for the same city (new listings 2,821, months of supply 6.4, average sale-to-original-list ratio 92.17%, share of inventory over 60 days 66.45%, pending sales YoY −12.7%). That object is where a real "is the market slowing" answer lives; quote the metric by name with its period and never blend two metrics into one number.
   - `redfin.listings.sold` with `{"region_id": 16163, "sold_within_days": 30}` returns homes that **closed**: `price`, `sold_date` ("2026-09-23"), `beds`, `baths`, `area_sqft`, `year_built`, `address`, `url`. Sold, with a date — this is the only call in the package that can answer "what do homes here sell for".
   - `redfin.search.listings` with `{"region_id": 16163, "page": 1}` returns up to **350** homes a page, so a whole neighbourhood is one credit rather than the 30 pages Zillow would need. Rows: `address`, `price`, `beds`, `baths` (one Seattle page carried 1.75), `area_sqft`, `status` ("Coming Soon"), `url`.
   - **`region_id` is required and is not a name.** The listing calls take a whole number and reject free text; `redfin.market.trends` on the region name is what returns one. Say the id you used, because a wrong id is a plausible answer for the wrong city.

## Reading the answer

- These are asking prices **from Zillow**. Say "listed at", never "worth"; say "sold for" only from `redfin.listings.sold`, and give the sale date with it.
- **Label which source each number came from.** Zillow asking prices and Redfin sold prices in one table are two different measurements, not a range; mixing them silently is the easiest wrong answer this skill can produce.
- A trend is a `period_start`–`period_end` pair, not "now": Austin's three-month window cannot answer "this week".
- Rental entries are communities with a floor-plan range, not single units: quote `min_rent`–`max_rent` and `availability_count`, not one number.
- `total_count` tells you how big the market is; 12 cards is one page of it. Say which you are quoting.
- A range of prices is more honest than an average, and an average over 12 listings is not a market average. Say "the 12 I saw ranged from X to Y".

## When a source fails

- A call that answers with a pending `job_id` is not a failure: wait the `poll_after_ms` it gives (about ten seconds if none), then read `upscrape_get_job_result`. Never restart a run that is still going.
- Zillow blocks intermittently. `zillow.listings.rent` was refused on one attempt and returned 12 listings on the next, 23 seconds later. One retry with a new operation key, then say the source is refusing and offer the other search.
- Do not substitute a for-sale search for a rental search. They answer different questions.
- Zillow covers the United States only. For any other country, say it is not covered and stop. Redfin covers the US and Canada; its trends set is the **top 50 metros**, so a small town gets listings and sold prices but no trend row — say that rather than reading a bigger city's trend as local.
- **Redfin's listing and sold calls reject a place name.** Passing `query: "Austin, TX"` fails `invalid_input` with `region_id is required`, and a string id fails `region_id must be a whole number`. Get the number from `redfin.market.trends` first, or use Zillow.
- `status` is not one value: a page carries mostly `Active` and a few `House for sale` (one real page had 12 `Active`, another 11 + 1). Filtering on `status == "Active"` silently drops real listings — including, once, the cheapest 4-bed in the sample — so read the field rather than filtering on it.
- `baths` is promised twice and exists nowhere: the capability description says "price, beds, baths and URL" and the **output schema** lists `baths` as an integer, yet none of 36 cards carried it. Do not print the column.
- The service retries internally: a page reporting `attempts: 2` took 21.8s and still billed **one** unit, so a slow page is not a second credit.

## How to answer

1. One sentence: what this market costs, in a range, and how many listings that is based on.
2. A table: address or area, beds, price or rent range, size, link.
3. The receipts footer: **Checked** (which searches, how many cards read, what `total_count` said), **Couldn't get**, **Cost** (one credit a call, times the calls; say so when the account settles at 0), **Next** (one offer: zoom to a neighbourhood, or check the same area next month).

## Never

- Never call a listed price a valuation, an estimate or a sold price.
- Never average prices across a whole city from one page of results and present it as the market.
- Never quote a min–max range from a page without saying what is in it: one real page carried a $22,000,000 seven-bedroom, two more at $9.9M and $14M, and a 5-bed card priced $350,000 that was really two units in one listing ("2702 S 2nd St #1 & 2"). Report the middle of the sample and the outliers separately, and check that a row's `beds` matches its description before you call it a house.
- Never describe a rental community as a single apartment.
