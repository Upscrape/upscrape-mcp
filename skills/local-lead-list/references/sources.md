# Local leads: exact calls

Re-measured live on 10 December 2026. Prices are `prepare` quotes and billing
blocks, not `describe_capability`.

| Call | Capability | Input | Billed | Notes |
| --- | --- | --- | --- | --- |
| Text search | `googlemaps.search` | `{"query": "coffee shops", "location": "Austin, TX", "limit": 10}` | **5** | 0.7s. Rows at `data.items`; envelope has `has_more` |
| Text search, 50 | same | `limit: 50` | **15** | charged 5 per 20 results returned, at least one page |
| Around a point | `googlemaps.nearby` | `{"lat": 30.2672, "lng": -97.7431, "radius": 1000, "query": "coffee", "limit": 10}` | **5** | adds `distance_m` per row |
| Enrich one business | `googlemaps.enrich` | `{"business_name": "Jo's Coffee", "city": "Austin"}` | **5** | `business_name` + `city`, `state`/`country` when ambiguous |
| Reviews | `googlemaps.reviews` | `{"feature_id": "<id>"}` | **10** default | charged 5 per 60 results, max 85; **a `limit` up to 60 makes it 5** (`limit: 20` quoted 5, no limit quoted 10) |
| Reviews, worst first | `googlemaps.reviews` | `{"feature_id": "<id>", "limit": 20, "sort": "lowest"}` | **5** | 20 rows, all rating 1 — a genuine worst-first block |
| One place | `googlemaps.place` | `{"query": "…"}` or `{"url": "…"}` | **5** | when you have neither a `feature_id` nor a business name+city |

`describe_capability` reports 15 for search and nearby, 10 for reviews — those are
ceilings. A ten-business list with details is 5 (search) + 5 each (enrich); ten
enriched businesses is 55 credits, so enrich only the shortlist the person names.

## The row, as it actually arrives

```
name          "Jo's Coffee – South Congress"
address       "1300 S Congress Ave, Austin, TX 78704"
phone         "(512) 852-2300"          ← missing on 7 of 10 rows in one search
website       "https://www.joscoffee.com/south-congress-jos"
rating        4.4
review_count  2022
types         ["Coffee shop","Cafe","Takeout Restaurant","Sandwich shop"]
hours         [{"day":"Thursday","hours":"7 AM–7 PM"}, … seven entries]
lat / lng     30.2510458 / -97.7493717
place_id      "ChIJ1S_Bov20RIYRe7MiR8tYawY"
feature_id    "0x8644b4fda2c12fd5:0x66b58cb4722b37b"
cid           "462561016830669691"
maps_url      "https://www.google.com/maps/place/?q=place_id:ChIJ…"
attributes    [{"name":"Wheelchair accessible entrance","value":true}, …]
photo_url / photos[].url   image links
```

`cid`, `attributes`, `photo_url`, `photos` and `lat`/`lng` exist and are not in
older notes. `attributes` is where accessibility and similar facts live — it is
the only field that answers "is it wheelchair accessible".

## Hours: the first entry is today

Ten of ten rows in an Austin search started their `hours` array with
**Thursday**, and that run was on a Thursday. So `hours[0]` is today — but do not
index on that assumption alone: match the entry whose `day` is today's weekday
name, and if no entry matches, quote the full week instead. There is no
open/closed flag and no timezone in the row, so never say a business is open now.

## Inputs

`googlemaps.search` accepts `query`, `location`, `limit`, `country`, `lang`,
`lat`, `lng`, `zoom`. The text search works with `query` + `location` and needs
no coordinates; `lat`/`lng` bias it when you have them. `googlemaps.nearby` is
the radius tool — `lat`, `lng` and `radius` are required there, and it is the
only call that returns `distance_m`.

## A review row

```
review_id      "ChdDSUhN…"
reviewer_name  "Yoon Pak"
rating         1
relative_time  "5 months ago"      ← no absolute date
text           "…"
language       "en"
photos         ["https://lh3.googleusercontent.com/…"]
owner_reply    absent unless the business replied
```

`relative_time` is a phrase, not a date, so "in the last six months" has to come
from your own reading of the phrases — do not convert them into dates.

## Failure behaviour

One search here failed on the first attempt with `upstream_error` and
`retryable: false`, then succeeded on a retry with a **new operation key** in
0.7s for 5 credits. So `retryable: false` on this capability does not mean a
retry is pointless: try once with a new key, then report that the map source did
not answer.

`has_more` and `data.summary.total_items` can disagree, and the summary sometimes
counts only the rows you were handed: show what you have, say more may exist,
and do not quote a total.
