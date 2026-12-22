---
name: competitor-ads
description: Use when someone asks what ads a brand is running, wants to see a competitor's ad creatives, wants to know how long an ad has been running, how heavy a rival's paid activity is, or how two brands' advertising compares, on Facebook, Instagram or Google, and for what TikTok's library discloses by advertiser entity outside the US. Covers the Meta ad library, Google ad transparency and TikTok's Commercial Content Library.
license: MIT
metadata:
  author: upscrape
  version: "0.6.0"
  homepage: https://upscrape.com
---

# Competitor ads

Answer what a brand is running, how long it has run, and how heavy the activity is — with the advertiser resolved first, so the answer is about that brand and not about everyone who mentions it.

Read `references/libraries.md` before your first run: it has the measured field shapes, the positional Google record, the entity traps, and what TikTok's library does and does not disclose.

## Before you answer

Read the `upscrape-answer` skill when the request has a judgement in it — heaviest, most, longest, best, how much, how does it compare — or is vague about the brand. It carries the matching, normalising and ranking rules this answer uses.

## The one mistake to avoid

**A keyword search is not an advertiser.** `fb-adlibrary.ad.search` matches ad copy, so a brand name returns influencers, competitors name-dropping it and hashtag spam. Measured on Gymshark: 5 of the 10 rows were other advertisers. So the order is always:

1. **Resolve the brand to its page** — `fb-adlibrary.advertiser.discover` with the name (10 credits). It returns `page_id` per page.
2. **List that page's ads** — `fb-adlibrary.advertiser-ads.list` with the `page_id` (10 credits). Every row is the brand's own, and `page_name` is the advertiser, not the caption.
3. Use `fb-adlibrary.ad.search` only when they want *who else* is running ads about a topic, or when the brand cannot be resolved at all.

That is 20 credits to reach a trustworthy Meta answer. Say so before starting; it is the difference between a real answer and a list of other people's ads.

**If the budget is under 20, the honest Meta answer does not exist** — say so, spend nothing, and offer the 20-credit run. Do not spend 10 on the resolve alone: it returns page names and ids and not one ad. Do not skip the resolve step either, to save 10: a page id from anywhere but a live lookup can belong to the wrong page and every row would still look plausible.

Above 20 the pieces do not all fit at once: 20 buys Meta, 25 adds a Google entity lookup, 30 adds a page of Google creatives. So at 20–24 run Meta and say Google was left out for cost; at 25–29 you can add the entity's disclosed count band but not its creatives — say which you did. A retry costs another 10, so at 20–22 there is no headroom — if a call fails the run ends; say that rather than retrying silently.

Google is **not** a substitute when the question is about Meta placements — it knows nothing about them — and it is a poor substitute for "what are they running" in general, because it answers by legal entity and country rather than by page. Offer it as a second surface, not a cheaper first one.

## Ask before you spend

1. "Which brand, and which country?" — the country is ad **targeting**, not the brand's home or the language. No country named: use `US` and say so; ask only when the market changes the answer materially (a brand that sells in one country, or a question that names a competitor's home market). Ask before you spend, but do not ask for what a stated default can carry. **The two capabilities take different countries.** `advertiser.discover` accepts only a two-letter code (`^[A-Z]{2}$`) — `ALL` is rejected there, so resolve in one market (theirs if they named it, the brand's main one if not) and say which you used. `advertiser-ads.list` and `ad.search` accept **`ALL`** for a worldwide answer. `advertiser-ads.list` and `ad.search` accept **`ALL`**, so "anywhere" or "worldwide" belongs on the list call; answering a worldwide question with a US-only list is a different answer. Use ISO codes: the UK is **`GB`**, not `UK`.
2. "Meta, Google, TikTok, or all three?" — Meta is the one people mean by "Facebook ads". Meta plus Google is 25–30 credits; **TikTok starts at 2** (entity lookup + report) and answers only outside the US.

Do not ask about creative text, date ranges or formats; the defaults are good and the filters cost nothing extra.

## What this costs

| Call | Credits |
| --- | --- |
| Resolve a Meta advertiser (`fb-adlibrary.advertiser.discover`) | 10 |
| One page of a Meta advertiser's ads (`fb-adlibrary.advertiser-ads.list`) | 10 |
| Keyword search across the Meta library (`fb-adlibrary.ad.search`) | 10 |
| One Meta creative in detail (`fb-adlibrary.ad.get`) | 10 |
| Google advertiser lookup (`google-adstransparency.advertiser.search`) | 5 |
| Google creatives for one advertiser id (`google-adstransparency.advertiser-ads.list`) | 5 per page, **with `limit` 25 or under** |
| Google creatives by keyword (`google-adstransparency.creative.search`) | 5 per page, **with `limit` 25 or under** |
| One Google creative in detail (`google-adstransparency.creative.get`) | 5 |
| TikTok advertiser lookup (`tiktok-adlibrary.advertiser.search`) | **1** |
| TikTok ads report for that advertiser (`tiktok-adlibrary.ads.report.get`) | **1** |
| TikTok supported regions (`tiktok-adlibrary.regions.list`) | **1** |
| TikTok keyword ad search (`tiktok-adlibrary.ad.search`) | **10** — and on 14 December 2026 it failed `upstream_error` twice, so do not spend it first |

**The Google "5 per page" is a `limit` you choose, not the default.** Measured 10 December 2026: both Google list calls price at **5 with `limit: 5` and still 5 at `limit: 25`**, and **10 at the schema's default `limit: 50`** — so a call that omits `limit` doubles the page price. Always pass `limit` explicitly on Google, and price the exact input with `upscrape_prepare`: `describe_capability` shows a ceiling (it says 10 for capabilities that bill 5 a page). Price the resolve first; price the list once you have the resolved `page_id`, because a preview priced with an id taken from a document is not a quote for your run. A Meta-only answer is 20. Meta plus Google is 25 for the entity's disclosed count band (20 + 5) and 30 with a page of its creatives (+5) — the +5s hold only when you set `limit`.

## Steps: Meta

1. **Resolve.** `fb-adlibrary.advertiser.discover` with `{"query": "<brand>", "country": "<the country they asked about, or the brand's main market when they named none>", "limit": 15}`. Read every suggestion, because they are not one brand (measured, Gymshark, GB):
   - the verified global page (`Gymshark`, `BLUE_VERIFIED`) — the ids in this file are from 10 Dec and are illustrations of the shape, never inputs
   - country pages with the same name (alias `GymsharkDE`, `GymsharkFRA`) — different pages, different ads
   - sub-brands (`Gymshark Women`) — a different advertiser
   - impostors: a stylised Unicode name (`𝐆𝐲𝐦𝐬𝐡𝐚𝐫𝐤`) with `NOT_VERIFIED`
   - and, for a short brand name, simply unrelated businesses that share its letters — 14 of 15 "Bombas" hits were a pizza chain, an art museum, a car wash and a lingerie brand

   Identify the page in this order, and say which rung you used:
   1. **The badge** — a `BLUE_VERIFIED` page with the brand's name.
   2. **Where its ads go** — `snapshot.link_url` on a page you have read. This is the strongest rung when a badge is missing.
   3. **Copy, category and alias** — when the ads route to a retailer instead of the brand's own store (Liquid Death's rows went through an `ampd.to` shoppable redirect naming Amazon, Target or Walmart, so the domain says nothing), the remaining evidence is that the copy names the brand or handles it (`@liquiddeath`), the category fits, and the alias is the brand's own handle. Four of those ten rows were creator-voiced `#ad` posts, so "the voice" is not uniform — say which of these you went on.

   Two things that are **not** evidence: a missing `page_alias` (genuine pages have none too) and a page being one of several. Say how many pages came back, how many you read, and that regional pages carry their own ads you did not read.

   If two candidates stay plausible and the budget does not cover a second listing, do not stall and do not guess silently: say which page you used, on what evidence, and that the other was not read and could change the answer. **Never take a `page_id` from this file or any documentation** — resolve it, or use an id or URL the person gave you.
2. **List.** `fb-adlibrary.advertiser-ads.list` with `page_id`, `country`, `active`, and an explicit `limit`. **Always pass `active`**: the default is `"all"`, so omitting it silently includes ended ads in a "what is running" answer. Use `10` as the read; the default `50` is more than the message budget and buys nothing. `limit` is a maximum, not a promise — `limit: 15` returned five rows for one brand, and that is the library being small, not an error — **every Meta call is 10 credits whatever the `limit`**, `min_credits_per_request` and `max_credits_per_request` are both 10, so a `limit: 1` run costs the same as a page of ten.

   **Do not filter by placement.** `platforms` takes lowercase values while rows report uppercase `publisher_platform`, the schema does not say whether it means "placed here" or "only here", and the filter saves no credits. Read the live list with the placement column and mark each row; `media_type` has its own vocabulary (`all/image/video/meme/none`) that does not match `display_format` (`DPA/DCO/VIDEO/IMAGE/CAROUSEL`), so filter on that only when the person's question is about format and you have read the enum.
3. **Read the creative by format** — `snapshot.display_format` is `DPA` (catalogue), `DCO` (dynamic), `VIDEO`, `IMAGE` or `CAROUSEL`:
   - `snapshot.body.text` is usually the copy, **but on a catalogue or dynamic row it can be an unreplaced template token** — `{{product.brand}}` appeared on 6–7 of 10 rows across two real runs. If it contains `{{`, or is empty, the readable line is `snapshot.cards[0].body` (and `cards[0].title`). If neither is text, say "catalogue ad, no single caption" rather than quoting a token
   - The reverse also happens: on VIDEO rows `body.text` holds the real copy and `cards` is absent, so try `body.text` first and fall back, never the other way round
   - `snapshot.title` is often null and sometimes a token (`{{product.name}}`); use the first sentence of the copy in the table unless the title is real text
   - **`cards` is present on some rows and absent on others, on the same page.** It held the only readable copy on the DCO rows of one brand and was missing from all ten of another's. When it is absent you have text and no creative asset: say ("I read the copy, not the images") rather than describing an ad you did not see. `snapshot.images` and `snapshot.videos` were empty on every row measured, but **each card carries `original_image_url`, `resized_image_url` and a product title**, so the creative is inspectable when a card exists
   - `snapshot.link_url` is the destination, which can be another country's store even on a US-targeted ad
4. **Dedupe by `collation_id`, then count groups.** Rows of one creative share a `collation_id`, so group on that and count groups, not rows: measured reads of 10 rows came out as 6 (Gymshark GB) and 8 (Allbirds) creatives.

   **Do not build a total out of `collation_count`.** Across four pages it behaved three different ways: one row per group carrying it with nulls elsewhere, every row carrying one with no repeated id, and a mix of both inside one page. It hints that a group exists; it never counts the library.

   Three things this key cannot do:
   - **A group can hold more than one flight.** The same `collation_id` came back with 6 Jul and 6 Oct starts, i.e. one creative relaunched. Report the flights: "since 6 Jul, relaunched 6 Oct".
   - **The id is not stable between runs.** The same legging-guide creative had `collation_id` 1598468401211630 in one read and 962109456874013 in another on the same day. Dedupe within a single read; never quote a `collation_id` to the person as the creative's identity and never carry one across runs.
   - **Identical copy under two different `collation_id`s is two creatives**, not a relaunch — the men's DCO and the shop-men video share the sentence "That first workout in your new gym fit >>>" with different formats and destinations. Count both and point out the shared line.

   Where `collation_id` is absent, fall back to copy + destination, and say that you did.
5. **Age and load.** Convert `start_date` (Unix seconds) to a date; running time = now − start. Count distinct creatives as the load. `end_date` on an active ad is the delivery window: usually today or within a day, and sometimes a day or three **before** today on a still-live row. That is the window, not a contradiction — do not report such an ad as expired.

6. **Always pass `active`, and use the right value.** It is a real filter with three settings, and each returns its own set: on one page, `"active"` gave 10 rows all live, `"all"` gave 10 rows of which **1** was live, `"inactive"` gave 10 rows none live (the table is in the reference). Two consequences:
   - For "what is running", `active: "active"` is the only honest call. The `"all"` page is ordered by impressions, so ended heavy hitters crowd the live ads out of it — reading "1 of 10 is live" off that page is an artefact of the page cut, not a finding about the brand.
   - For history, call `"inactive"` separately and date the gap yourself.

   **`has_more: false` does not mean you have everything.** All three calls above returned `has_more: false` with `total: 10`, which cannot be true of all three at once, so treat `has_more` as page metadata rather than proof of completeness. Say "10 live creatives on the first page", not "Allbirds runs 10 ads".

   An empty **active** answer for a real brand is not proof it stopped advertising: check the page id (wrong page, right silence), then read `"inactive"` to see whether it ever ran ads.

## Steps: Google

1. **Resolve.** `google-adstransparency.advertiser.search` with the brand or domain (5 credits). It returns several legal entities, and choosing wrongly changes the answer completely. Measured for "gymshark":

   | Entity | Region | Disclosed ad count |
   | --- | --- | --- |
   | Gymshark Ltd | GB | 10,000–20,000 |
   | Gymshark USA Inc | US | 6,000–7,000 |
   | GYMSHARK LTD | GB | 1 |
   | GYMSHARK TOPCO LIMITED | GB | 1 |

   A one-ad entity is a website-verification stub, not an advertiser. Pick the entity for the country asked about, name the count band as Google's own disclosure, and say the other entities exist.

   **Google cannot be filtered to an arbitrary country, whatever the entity's registration.** `delivery_country` accepts `US` and `DE` only, so even a GB-registered entity gives no UK-only view — the entity's country is where it is registered, not a delivery filter. Say that plainly: "this is the GB-registered entity's ads worldwide; Google exposes no UK delivery filter" rather than labelling them UK ads. One creative's detail carries per-region entries if you need that, at 5 credits. A domain lookup can also return nothing (`allbirds.co.uk` → zero advertisers); that is absence of an entity, not absence of ads.
2. **Creatives.** `google-adstransparency.advertiser-ads.list` with the `advertiser_id` (5 per page) gives that entity's creatives. `google-adstransparency.creative.search` (5 per page) resolves a *name* and returns the top matching entity's creatives — fine for a quick look, wrong when they asked about a specific country.
   It is not always several: `allbirds` returned exactly **one** entity (`total_items: 1`, region US, 1,000–2,000 ads) with no stub at all. Check `total_items` before hunting for the entity you expected. And the band does not say over what period it counts, so it supports "Google discloses 1,000–2,000 ads for this entity" — never "they run that many now".

3. **Read the positional record.** Google returns numbered keys, not names: `1` advertiser id, `2` creative id, `3` creative payload, `4` a format code, `6` first shown, `7` last shown, `12` advertiser name, `13` a number. `6` and `7` are `{"1": unix_seconds, "2": nanoseconds}`; convert them and report first-shown and last-shown dates. Do not name the format codes or `13`: codes 1, 2 and 3 all occur (2 is a third of a real page), the same code carries different payloads, and `13` is labelled "regions" by the schema while running to four digits. Filter with the API's own vocabulary (`TEXT`/`IMAGE`/`VIDEO`, `SEARCH`/`YOUTUBE`) and report the named thing.

   A page is a **cut of unknown total**: two 40-row pages of one entity both returned `has_more: false` while sharing only 18 ids, and one page omitted a row shown more recently than anything on it, so neither the ordering nor the flag proves completeness. Say "40 creatives from one page", never "40 ads". `fields` needs `collection_path` (`/items`) on Google as well as Meta, or the projection returns `{}`.
   A named-format answer costs the extra page: filter with `creative_format` rather than inferring format from the code.

## Steps: TikTok

1. **Look the advertiser up as a legal entity** — `tiktok-adlibrary.advertiser.search` with `{"query": "<brand>", "limit": 5}`, 1 credit. Rows are `{business_id, name}` and are entities, not pages: a real Nike read returned "NIKE COM SRL" and "NIKE Retail B.V." and nothing else. **`country` is rejected here** (`invalid_input: country is not allowed`), so this call is region-free.
2. **Ask what it disclosed** — `tiktok-adlibrary.ads.report.get` with `{"business_id": …, "advertiser_name": …, "country": "GB"}`, 1 credit, returning `ad_activity{columns:[region,percent]}` and `ad_published{columns:[date,total_count]}`. **Empty `rows` is an answer**: no ads disclosed for that entity in that region and window. Say that, and do not escalate to the 10-credit creative calls to "check".
3. **Check the region is even covered.** `tiktok-adlibrary.regions.list` (1 credit) returns the library's scope: the EU set plus GB, Brazil and Türkiye. **The United States is absent**, so a US TikTok question has no answer from this source — offer Meta or Google instead and say why.
4. **Do not open with `tiktok-adlibrary.ad.search`.** It is 10 credits and it failed `upstream_error` on both `GB` and `ALL` on 14 December 2026, twice, for 20 credits and no rows. If the entity path above produced a business id, the advertiser's own 10-credit creative list is the better spend — but say it is untested rather than implying it works.

## Facebook against Instagram

One creative carries a **list** of placements (`publisher_platform`), so there is no "Facebook version" and "Instagram version" of an ad to compare — the copy is shared. What you can answer is coverage: which creatives include Facebook, which are Instagram-only, and how the split falls.

Both brands read, same day, same method: **Gymshark GB — 9 of 10 rows Instagram-only**, one on Facebook + Instagram + Audience Network. **Allbirds worldwide — 0 of 10 Instagram-only**, every row on Facebook + Instagram + Audience Network + Threads, five adding WhatsApp. So placement is a brand fact, not a platform fact, and the placement column is the answer.

When the person asks for Facebook and every live row is Instagram-only — Liquid Death came back **10 of 10** that way — say exactly that: the library is Meta's, and no live row in this read lists the Facebook placement. Do not reach for `ad.search` to conjure Facebook rows.

Never claim different copy per placement, and never filter by `platforms` to answer this: see the filter warning under step 2.

## Reading the answer

- **A page is not the library.** `total_items` counts the rows in this answer, and `has_more` with `next_cursor` means more exist. Report "10 creatives sampled" and never "the brand runs 10 ads".
- **The number that matters is age.** A creative running 64 days is doing the work; ten launched together last week is a test. Say which pattern you see.
- **The two platforms count differently.** Meta reports creatives; Google reports an ad-count band per advertiser. Never add them.
- **`targeted_or_reached_countries` was empty on every row of both brands**, so the only geography in the payload is the destination link and the `country` filter you passed. Say which you used.
- **No spend, ever.** Meta returns `spend: null`, `currency: ""`, and `impressions_index`/`reach_estimate` that are -1 or null on commercial ads; Google discloses counts, not money. The closest weight is Google's `ad_count_min`/`ad_count_max`. Never convert a count band into a budget — it says nothing about CPMs.
- **Filter values are the schema's, not yours.** `sort_by` exists but did not return newest-first in testing, so sort by `start_date` yourself. `platforms` and `media_type` take values from `upscrape_describe_capability`; read them rather than guessing, and if they asked for "Facebook" while the sample is Instagram-only, say which placements you actually saw.
- **Country ≠ destination ≠ language.** A US-targeted ad can be written in Spanish and link to a UK shop.

## When a source fails

- A pending `job_id` is not a failure: wait `poll_after_ms` (about ten seconds if none), then read again. Never restart a run that is still going.
- A cut answer is normal, and not only on big pages: one **three-row** page was cut at 24,185 bytes because a single DPA row carries six product cards. Judge by card count, not row count. A ten-ad page ran 41–64 KB. Read it back with `collection_path: "/items"`, projecting only the columns you show. **Never project `/snapshot/cards` or `/snapshot/videos` whole** — with full cards the read-back still truncated at 4 of 10 rows; project `/snapshot/cards/0/body` and `/snapshot/cards/0/link_url` instead, which returned all ten. `format: "json_chunk"` is the fallback.
- Both Meta calls are slow and the spread is wide (measured spread is in the reference), so wait rather than assuming something is stuck. A retry you start costs another 10 credits; the API's own retries are free.
- An `invalid_input` reply can still carry a completed job: read it before re-running.
- One retry with a new operation key, then name the platform that failed. A slow Google page reporting `attempts: 3` still bills once.
- An empty Meta result for a real brand is usually the wrong page or the wrong country. Try the country the brand is registered in, or resolve the advertiser again with the domain.
- TikTok has no US option in its ad library and returned nothing in testing: do not offer TikTok coverage.

## How to answer

1. One sentence: is this brand advertising heavily, quietly, or only in some markets — with the number behind it.
2. A table of creatives: placement, first line of the ad, format, running since, link.
3. The advertisers found, and which one you used (Meta page; Google entity and its count band).
4. Receipts: **Checked** (page/entity, country, rows read of how many), **Couldn't get**, **Cost** — one sentence: "20 credits at published rates (2 × 10); `credits_charged: 0`, settled by contract, so nothing was deducted here." Never say free, never state a balance you were not given, **Next** (one offer: a weekly watch, or the same brand on the other platform).

## Never

- Never call a keyword search the brand's ads, or present another advertiser's creative as theirs.
- Never pick an unverified lookalike page, a country page or a sub-brand without saying which you chose.
- Never estimate spend, and never multiply an ad-count band into money.
- Never describe creative copy you did not read in the result.
- Never say a brand has stopped advertising because one search came back empty.
