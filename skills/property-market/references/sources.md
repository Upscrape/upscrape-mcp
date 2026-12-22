# Property market: exact calls

Verified against the live API on 9–10 December 2026. Each call is 1 credit.

| Call | Capability | Input | Measured |
| --- | --- | --- | --- |
| Resolve a place | `zillow.location.suggest` | `{"query": "Austin, TX"}` | 1.7–2.1s on 10 Dec 2026; `suggestions[0]` has `city`, `state`, `id`, `latitude`, `longitude`, `display_name` (which comes back as "Austin TX", without the comma) |
| Rentals | `zillow.listings.rent` | `{"query": "Austin, TX"}` | 12 communities in 23s; `min_rent`, `max_rent`, `availability_count`. Refused once before working |
| For sale | `zillow.search.listings` | `{"query": "Austin, TX", "page": 1, "max_results": 12}` | 12 cards in 1.9–10.8s on 10 Dec 2026, page 3 in 21.8s, so the wait does not track the page number; `price`, `beds`, `area_sqft`, `address`, `status`, `url`; no `baths`. Envelope: `total_count` 4,776 for Austin, `has_more`, `next_page` |
| Radius | `zillow.spatial.by_coordinates` | `{"latitude": 30.2672, "longitude": -97.7431, "radius_miles": 5, "max_results": 12}` | 12 homes in about 21s on 10 Dec 2026 (two internal attempts, one credit); each has `distance_miles` and a nested `listing`. `radius_miles` defaults to 5, maximum 100. Nested rows also carry junk `page: 0` and `collected_at: ""` |
| Boundary | `zillow.spatial.by_polygon` | polygon coordinates | returns homes inside the shape with distance from its centre |

## Traps found by running them

- Rentals and for-sale searches are separate capabilities with separate shapes; do not swap them.
- Zillow answers `blocked` intermittently, and the error says the retry needs a new operation key. Retry once; it worked on the second attempt on 9 Dec.
- Calls are usually fast (2–3s). When the first response has no data, read the job again with `upscrape_get_job_result` instead of starting a second job, or the same work is paid for twice.
- The spatial calls need a `listing` object read out of each result: the price and address sit inside it, not at the top level.
- Zillow is US only. A non-US place name returns no suggestion, which is the correct answer to report.
- `max_results` on a search is capped at 12: a larger number silently returns 12, so a size- or price-filtered read costs a credit per dozen cards, and there is no price, beds or type filter to narrow it first.
- Prices in one page can span two orders of magnitude: a real Austin page held a $22,000,000 seven-bedroom beside a $275,000 four-bedroom, and one $350,000 "5 beds" card was two units in a single listing. Report the middle and the outliers separately.
- `baths` is promised by the capability's description ("price, beds, baths and URL") **and by its output schema** (an integer field), and is in none of 36 cards. Do not print the column; both promises are wrong, not the skill.

## Redfin: sold prices and published trends, measured 14 December 2026

Added because Zillow cannot answer two questions this skill's own description used to rule out: what homes
**sold** for, and whether a market is moving. Every call below is **1 credit**.

| Call | Capability | Input | Measured |
| --- | --- | --- | --- |
| Market trend | `redfin.market.trends` | `{"region": "Austin, TX", "metric": "median_sale_price"}` | `rows[]` of `{period_start, period_end, value, change_pct, metrics{}}`; Austin read `value` 520,229, `change_pct` −0.91, window 2026-09-01 → 2026-11-30. Envelope: `dataset: monthly_top_50_cities`, `frequency: "Rolling 3 Months"`, `last_updated: 2026-12-03`, `change_basis: percent`, `currency: USD`, **`region_id: 30818`**, `region_type: City` |
| 53 series for the same city | same | same | `rows[0].metrics` carried NEW LISTINGS 2,821, MONTHS OF SUPPLY 6.4, AVERAGE SALE TO ORIGINAL LIST RATIO (%) 92.17, PERCENT INVENTORY OVER 60 DAYS (%) 66.45, PENDING SALES YOY (%) −12.7, MEDIAN SALE PRICE PER SQ.FT. ($) 289.14, MEDIAN NEW LISTING PRICE PER SQ.FT. YOY (%) −4.81, ACTIVE LISTINGS YOY (%) −5.18, SHARE SOLD ABOVE ORIGINAL LIST YOY (PPTS) 0.86 |
| For sale | `redfin.search.listings` | `{"region_id": 16163, "page": 1}` | 2.5s. Up to **350** homes a page at `data.listings`: `address`, `price`, `beds`, `baths` (1.75 on one card), `area_sqft`, `status` ("Coming Soon"), `property_id`, `url`, `collected_at`; envelope `has_more`, `end_page` |
| Recently sold | `redfin.listings.sold` | `{"region_id": 16163, "sold_within_days": 30}` | 3.5s. Closed sales with `price` (461,278), **`sold_date`** ("2026-09-23"), `beds`, `baths`, `area_sqft`, **`year_built`**, `address`, `url` |
| Rentals | `redfin.listings.for_rent` | `{"region_id": …}` | same shape family as for-sale; not re-measured on 14 Dec |
| One agent | `redfin.agent.profile` | agent url | 5 credits — the only expensive call here |

Traps found by running them:

- **`region_id` is mandatory on the three listing calls and must be a whole number.** `{"query": "Austin, TX"}`
  fails with `invalid_input: region_id is required`; `{"region_id": "3081"}` fails with `region_id must be a
  whole number`. `redfin.market.trends` on the region **name** returns the id, which is the cheapest way to
  get one — Seattle is `16163` (from the schema's own example), Austin `30818` (from the trends read).
- **Redfin has `baths`, Zillow does not.** The column Zillow promises twice and never returns is present on
  every Redfin card, so a bedroom-and-bathroom question belongs on Redfin.
- **`status` is not "Active" only**: a Seattle page opened with `"Coming Soon"` cards, so filter by reading,
  not by equality.
- **The trends set is the top 50 metros** (`monthly_top_50_cities`). A small town gets listings and sold
  prices but no trend row; do not borrow a metro's trend for it.
- Asking prices (Zillow, Redfin for-sale) and sold prices (Redfin sold) are different measurements. Label
  every number with its source and its kind, and give the `sold_date` with any sold price.
