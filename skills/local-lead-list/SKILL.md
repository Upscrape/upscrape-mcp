---
name: local-lead-list
description: Use when someone wants a list of businesses in a place, such as coffee shops in Austin, plumbers near a postcode, gyms in a district, or a prospect list with phone numbers, websites, ratings and opening hours. Also for finding one business's details or its recent reviews.
license: MIT
metadata:
  author: upscrape
  version: "0.6.0"
  homepage: https://upscrape.com
---

# Local business lists

Build a clean list of local businesses with the details a person can act on: phone, website, rating, hours, and the exact spot.

Run each call with `upscrape_execute`, giving the capability id and the input listed in the references. Rows, fields and the failure behaviour are measured in `references/sources.md`.

## Before you answer

Read the `upscrape-answer` skill when the request contains a judgement — cheapest, best, the same, compare, worth it — or is misspelled, vague or in a different unit from the data. It carries the matching, normalising and ranking rules this skill's own answer uses.

## Ask before you spend

1. "What kind of business, and where?" — a plain category and a place name. A city is enough; a street or postcode is better.
2. "How many, and do you need contact details for each?" — default 10 businesses, no enrichment.

## What this costs

| Call | Credits |
| --- | --- |
| Search by text ("coffee shops in Austin"), first page | 5 |
| The same search read to 50 results | 15 |
| Search around a point (needs coordinates) | 5, or 15 to 50 results |
| Enrich one business into deeper details | 5 |
| Recent reviews for one business | **10 with no `limit`, 5 with a `limit` up to 60** — 5 per 60 reviews, max 85 |

Searching is charged by page, not by result: ten businesses is one page, 5 credits, and asking for three costs the same page. The capability's own headline price reads 15 because that is its ceiling for 50 results; `upscrape_prepare` quotes what this call costs, so always quote from prepare. So a 10-business list with details for each is 5 + 50 = 55. Say that before enriching, and enrich only the shortlist the person names.

## Steps

1. Call `googlemaps.search` with `query` ("coffee shops"), `location` ("Austin, TX") **and an explicit `limit`** — the capability's own default is 60, three billed pages. Ten is the usual answer and the usual price. Add `country` when the place is ambiguous — as a **two-letter code** (`"GB"`, `"US"`): `"United Kingdom"` is rejected with `country has an invalid format`.
2. Send `query`, `location`, `limit`. The schema also accepts `lat`, `lng` and `zoom`, which bias a text search rather than replacing `location`; `googlemaps.nearby` is the proper radius call. Read rows back with `collection_path: "/items"` (the raw payload nests them at `results[0].data.items`). Each row carries name, address, phone, website, rating, `review_count`, `types`, `hours`, `lat`/`lng`, `place_id`, `feature_id`, `cid`, `maps_url`, `attributes` and photo URLs.
3. An attribute the source does not answer — "takes new patients", "does home visits", "accepts insurance" — is **not a field**. `attributes` covers accessibility and similar, nothing commercial. Answer it from what the listing and reviews actually say (a practice replying with its new-patient price, a reviewer mentioning a two-month wait to register), and label it as that: "from their reply", "a reviewer said". Never state it as fact.
4. Distance: every row carries `lat`/`lng`, so a radius question is arithmetic you can do for free — compute the straight-line distance from the point they named, label the column "computed", and say it is straight-line, not walking. Only reach for `googlemaps.nearby` (5 credits, needs `lat`, `lng` and `radius`) when you want the source's own `distance_m`, and do not pay for it to answer something already in the payload. When they say "central X" without a point, pick the obvious landmark or the city centroid, **state the coordinates you used**, and note that distances change if the origin moves — one practice sat 1.4 km from the centre point and closer to another.
5. Only if asked for more detail per business, call `googlemaps.enrich` one business at a time with `business_name` plus `city`, and `country` when ambiguous.
6. Only if asked about reputation, call `googlemaps.reviews` using its `feature_id`, with **`limit` and `sort`**. "Is the field weak" is a reputation question about twenty businesses and 5 credits buys one, so spend on the **highest review volume** — the leaders define the field — and say plainly that the rest are rating-only. A 5.0 from 17 reviews is not a verdict; a years-long complaint pattern in 20 one-star reviews is. `sort` is `relevant`, `newest` (the default), `highest` or `lowest`, and it is the whole answer to "are they any good": `sort: "lowest", limit: 20` returned twenty consecutive 1-star reviews for one plumber and the pattern in them was the finding. Read the text, not just the stars. Series like one bad week are noise; the same complaint across years is not. `googlemaps.place` opens one place by `query` or `url` when you have neither.

## Reading the answer

- **A page can come back far short of your `limit` and still bill the whole page.** `limit: 20` on "bakery" in one Manchester suburb returned 8 rows for 5 credits, with `has_more: false` — so a thin category and a truncated answer look different, and you should say which you think it is. A short page is not a failure, and it is not proof the area is empty either.
- `hours` can be **absent entirely** on a real business, not just short: one bakery row had no `hours` key at all. Say "hours not listed" rather than quoting a blank week.
- **A review page truncates around 24 KB.** A `limit: 20` request in a `success: true` envelope came back `result_complete: false` after 14 rows, cut mid-`owner_reply`, and the last six held two of the three serious complaints. Read the rest with `format: "json_chunk"`, and never summarise "the worst reviews" from a page you have not confirmed is whole.
- Phone and website are often missing, including for good businesses. Show the column empty and say which ones did not return a number; that is normal, not a failure.
- There is no `category` field: the row carries `types`, a short array like `["Coffee shop", "Cafe"]`. Lead with the first entry and say it is the source's label.
- Chains repeat across a city. Group by name and say "11 results, 4 of them Starbucks" rather than padding a list with branches. **A chain can also appear only once**: a single Benito Lounge row and a single Cake Box row were both franchises, and the only tell was the website domain (`thelounges.co.uk`, `cakebox.com`) — `types` and the name carry no marker. Read the domain before you call a business independent.
- Rating without a review count is meaningless: always show both (`rating`, `review_count`).
- `distance_m` only exists on the point search, so a distance you show from a text search is yours: compute it from `lat`/`lng` and label it computed and straight-line.
- Hours come as seven `{day, hours}` entries with no open/closed flag. **The first entry is today** — ten of ten rows in a Thursday run started with Thursday — but match on the `day` name rather than the index in case that changes, and quote the whole week if nothing matches. Never say a business is open right now.
- `has_more` can disagree between `data` and `data.summary`, and `summary.total_items` sometimes counts only the rows you were given. When they disagree, show the rows you have and say "more may exist"; do not quote a total. **Reviews do this too**: a 20-review request returned `summary.has_more: true` with `total_items: 20` and `next_cursor: "r1:20:"` while the envelope said `has_more: false`.
- **Drop what is not the thing they asked for, and say you dropped it.** A "dentist" search returned a dental hospital, which is not a practice you register with; a "bakery" search returned a wine shop and a pizzeria. `types` is the only guide, and it is the source's, so name the rows you removed and why.
- A business whose `website` is on a different domain from its name is worth one line — renamed or rebranded places are common in lead lists, and the source returns what it returns.
- `attributes` is the only field with things like "Wheelchair accessible entrance". If they asked about accessibility, read it; do not infer it from `types`.
- **The `hours` string itself is sometimes the answer**: values of `"Open 24 hours"` and `"Closed"` appear instead of a time range, and eight of twelve plumbers in one Leeds search read `"Open 24 hours"` seven days a week. That is a call-out line or a lead-generation front far more often than a real local firm — say so, and still never claim a place is open right now.
- Some rows carry `action_links` (`{"label": "Book online", "url": …}`), which can be the only third-party-verifiable thing in the row — a Checkatrade profile, for instance. Worth one line when present.
- A review row is `review_id`, `reviewer_name`, `relative_time` ("5 months ago"), **`published_at`** (ISO 8601, `2026-06-14T14:08:23Z`), `text`, `rating`, `language`, `photos[]`. Use `published_at` when the age matters — "the same complaint from 2019 and from this year" is a different finding from "one bad month" — and keep `relative_time` only when you are quoting the source's own wording. **`owner_reply` appears only when the business actually replied** — twenty lowest-rated rows for one business had no such field at all, which is itself the useful fact about that business.

## When a source fails

- A call that answers with a pending `job_id` is not a failure. Wait the `poll_after_ms` it gives (about ten seconds if none), then read `upscrape_get_job_result`; repeat until it finishes. Never run the same search twice.
- A failed search: one retry with a **new** operation key, then say the map source did not answer. A search here failed once with `upstream_error` and `retryable: false` and then succeeded on the retry in 0.7s, so that flag is not a reason to give up — one retry, then report it.
- A business with no website or phone is normal, not an error: show the field as empty and say so.
- Enrichment can return fewer fields for small businesses. Report what came back, never fill gaps from another business.

## How to answer

1. One sentence: how many businesses, in what area, and the standout (highest rated with real review volume).
2. A table: name, type, rating (count), phone, website, the hours for the day they asked about, and a **verdict column** when they asked which are any good — "reviews read" for the ones you actually read, "rating only" for the rest, so nobody mistakes an unread business for a judged one. Links as `maps_url`.
3. The receipts footer: **Checked** (search used, results returned), **Couldn't get**, **Cost** (units billed times the published page price; say so when the account settles at 0), **Next** (one offer: enrich the top 5, or pull reviews for the top one).

## Never

- Never invent a phone number, website or opening time.
- Never present a chain branch list as independent businesses.
- Never claim a business is closed, new or busy without a field that says so.
