# Meta and Google ad records, measured

Everything here is from live calls on 10 December 2026: `gymshark` in `US` and `GB`, and `Allbirds` in `US` and `ALL`, plus one page read of Gymshark's `GB` ads. The numbers below are the ones that change how you read a row.

## Meta: the four capabilities, and which one answers which question

| Question | Capability | Input | Credits | What it gives |
| --- | --- | --- | --- | --- |
| Which page is this brand? | `fb-adlibrary.advertiser.discover` | `query`, `country`, `limit` | 10 | `page_id`, `name`, `page_alias`, `category`, `verification` |
| What is this page running? | `fb-adlibrary.advertiser-ads.list` | `page_id` (+ `country`, `active`, `limit`, filters) | 10 | the page's own ads, `page_name` = advertiser |
| Who is advertising about this topic? | `fb-adlibrary.ad.search` | `query` (+ filters) | 10 | ads whose **copy** matches — includes other advertisers |
| One creative in detail | `fb-adlibrary.ad.get` | archive id | 10 | the detail payload for that ad |

Both calls are slow and the spread is wide, so wait rather than retrying: over seven runs discovery took 10.3–43.7s and a page listing 8.7–19.0s. Nothing here justifies a second call because the first looked stuck. A ten-ad page ran 41,931–64,189 bytes against a 24,576-byte budget.

## What discovery actually returns for a real brand

`{"query": "gymshark", "country": "US", "limit": 5}` returned five "Gymshark" pages. This capability takes a two-letter code only — `ALL` is rejected here, unlike the list and search capabilities, which accept it. The count is a limit, not a list: the same query in `GB` with `limit: 15` returned **nine** — these five plus `Gymsharkk`, `Gymsharker-mall`, `Shop G-ymshark` and `Omkar Sandbhor - Average Gymshark`. Three pages carry the display name "Gymshark" exactly (the global page and the DE and FRA pages); `Gymsharkk`, `Gymsharker-mall`, `Shop G-ymshark` and `Omkar Sandbhor - Average Gymshark` are separate lookalikes.

| name | page_alias | page_id | verification | what it is |
| --- | --- | --- | --- | --- |
| Gymshark | Gymshark | 129669023798560 | `BLUE_VERIFIED` | the global page — the one to use |
| Gymshark Women | gymsharkwomen | 102590181603009 | `NOT_VERIFIED` | sub-brand, its own ads |
| Gymshark | GymsharkDE | 851912871617971 | `BLUE_VERIFIED` | German page |
| Gymshark | GymsharkFRA | 1837955766495066 | `BLUE_VERIFIED` | French page |
| 𝐆𝐲𝐦𝐬𝐡𝐚𝐫𝐤 | (none) | 1236857232849573 | `NOT_VERIFIED` | stylised impostor |

The alias, the verification badge and the category are what separate them, so always print the alias and the id you used.

**The badge is not a guarantee, and its absence is not a verdict.** `Allbirds` in `US` with `limit: 15` returned **fifteen** pages and **none verified** — among them `All Birds Are Bad`, `Allbirds 𝐖𝐚𝐫𝐞𝐡𝐨𝐮𝐬𝐞`, `AllBirds Lather Shoes Co`, `AllbirdsOnline`, plus seven regional pages (Canada, Australia, Ireland, Nordic, Benelux, Middle East, New Zealand) that advertise separately. `limit` is a maximum: 15 found fifteen Allbirds pages, while the same 15 returned **five** for Liquid Death because five is all there is. What identified the real one (`Allbirds`, alias `weareallbirds`, id `778794852137593`) was `snapshot.link_url`: its ads pointed at allbirds.com and allbirds.co.uk. When no page is verified, identify by destination, say the badge is missing, and name the regional pages you did not read.

**The destination rung fails for retail-led advertisers.** `Liquid Death` returned five pages, none verified, and all ten of its live rows linked through `https://ampd.to/?retailer=…` — a shoppable redirect naming the retailer (`amazon` eight times, `target` once, `walmart` once) and never the brand. The page used (`DrinkLiquidDeath`, id 2012750189007245, category Product/service) was identified by the alias being the brand's handle and by the copy being in the brand's voice. The second same-named page (category **Food & Drink**, no alias) was left unread at a 22-credit ceiling, and the answer had to say so. A missing `page_alias` is not an impostor tell: two of those five genuine pages had none.

## A row from `advertiser-ads.list` (projected)

```
page_name          "Gymshark"
page_id            "129669023798560"
is_active          true
start_date         1791356400        → 2026-10-07
end_date           1796889600        → 2026-12-10 (the delivery window, i.e. today)
publisher_platform ["FACEBOOK","INSTAGRAM","AUDIENCE_NETWORK","THREADS"]   (shape only — no Gymshark GB row carried THREADS; Allbirds rows did)
collation_id       "1598468401211630"   (shared by the group; run-scoped, not stable)
collation_count    2                 (one row per group carries it; the others are null)
snapshot.display_format  "DCO"
snapshot.title     null
snapshot.body.text "Your full Gymshark legging guide 🖤🔥"   (can be a template token — see below)
snapshot.link_url  "https://www.gymshark.com/collections/must-have/womens"
```

Observed `display_format` values: `DPA`, `DCO`, `VIDEO`, and image/carousel creatives. On the Gymshark page `DPA` carried its products in `snapshot.cards` and titles appeared on `DPA` rows ("Black fits 🤝 Gymshark"). `cards` is not dependable either way: on one page read with `active: "active"` it was **absent on every row** (Allbirds), on another present on **3 of 10** — the DCO rows (Liquid Death) — and `snapshot.images` and `snapshot.videos` were empty on both. Where cards exist they carry `original_image_url` and `resized_image_url` per card (Bombas: three rows, six cards each, real CDN JPEGs), so that is the way to see the creative. Where the creative lives is not fixed per format; check the row you are describing and say when you could read only the copy.

**Tokens are everywhere, and there are at least two.** `snapshot.body.text` was the literal `{{product.brand}}` on 6–7 of 10 Gymshark `GB` rows across two runs, and `snapshot.title` was `{{product.name}}` on 9 of 10 Allbirds rows. `snapshot.images` was empty on **all ten** rows of that Allbirds page and `snapshot.videos` empty too, so the creative is entirely in `snapshot.cards` more often than the format names suggest. The readable line then lives in `snapshot.cards[0].body` / `cards[0].title`; where both fields agree, `body.text` is dependable. The reverse case exists too: on VIDEO rows `body.text` is the real copy and `cards` is absent — so try `body.text` first, fall back to the card, and if neither is text say "catalogue ad, no single caption" instead of quoting a token.

**Duplicates, measured on three pages.** Group on `collation_id`; `collation_count` is not a usable total. On Gymshark's GB page one row per group carried it (values 1, 2, 3, 6, 7 and 9 seen) and the rest were null, with a group of three and a group of nine inside a ten-row page — 10 rows, 6 creatives. On Liquid Death's page **every** row carried one (eight 1s, two 2s) and no id repeated at all, so a `2` there meant the partner row was not in the page. Same field, two behaviours; neither tells you the size of the library.

Three limits of the key:

- **One group can hold two flights.** A live read returned the same `collation_id` with 6 Jul twice and 6 Oct once: one creative relaunched. Report the dates, not a single "since".
- **`collation_id` is not stable between runs.** The legging-guide creative was 1598468401211630 on 10 Dec and 962109456874013 on a later read the same day, with the first flight dated 6 Jul rather than 7 Oct. Dedupe inside one read; never quote the id as an identity and never carry it to another run. The same caution applies to this file's own example rows: they show shape, not current values.
- **Identical copy, different `collation_id`, different format or destination = two creatives.** The men's DCO and the shop-men video both say "That first workout in your new gym fit >>>". Count two, and name the shared line.

Placement is a brand fact at the extremes: Liquid Death's ten live rows were **10 of 10 Instagram-only**, the opposite of Allbirds' 0 of 10. A "Facebook and Instagram" question whose whole page is Instagram-only needs that said plainly, not smoothed over.

`sort_by: "impressions"` is the default and did not come back in date order; `active` also defaults to `"all"`, so a "what is running" call must pass `active: "active"`. Every Meta call is 10 credits at any `limit` — `min_credits_per_request` equals `max_credits_per_request` (both 10) on all three list/discover/search capabilities, so `limit: 1` is not cheaper than `limit: 10`.

## "Is it advertising at all?" — the full library, not the live sample

`Allbirds`, page `778794852137593`, `country: "ALL"`, `limit: 10`, three calls back to back on 10 Dec:

| `active` | rows | of which `is_active: true` | `has_more` |
| --- | --- | --- | --- |
| `"active"` | 10 | **10** | false |
| `"all"` | 10 | **1** | false |
| `"inactive"` | 10 | 0 | false |

Two rules fall out of that table. `active` is a real filter with its own set per value, so `"active"` is the only honest way to answer "what is running" — the `"all"` page is impression-ordered, and nine ended heavy hitters crowded the live ads out of it. And `has_more: false` on all three cannot mean "that was everything" in all three, so it is page metadata, not proof of completeness.

This also corrected an earlier reading of mine: from `active: "all"` I had written down "10 creatives in total, 1 active, one ad switched on after a two-month gap". The page was simply the wrong one to read that from — the brand had ten live creatives. A blank or thin active answer for a real brand means check the page id, then read `"inactive"` for history.

Placement is worth printing: in two independent `GB` reads of Gymshark, 9 of 10 rows were `publisher_platform: ["INSTAGRAM"]` only and one was `["FACEBOOK","INSTAGRAM","AUDIENCE_NETWORK"]` — the same split both times. A question about "Facebook ads" deserves the placement column, not an assumption.

Do not try to filter it: `platforms` in the schema is lowercase while the rows are uppercase, and nothing published says whether it matches rows that carry the platform or only rows that carry it alone. The filter also saves nothing, because the price is per request.

## Google: entity resolution is the whole answer

`{"query": "gymshark", "limit": 5}` returned four advertisers in 2.9s:

| name | region | ad_count_min | ad_count_max | advertiser_id |
| --- | --- | --- | --- | --- |
| Gymshark Ltd | GB | 10,000 | 20,000 | AR05501100765344694273 |
| Gymshark USA Inc | US | 6,000 | 7,000 | AR01822115136316375041 |
| GYMSHARK LTD | GB | 1 | 1 | AR12806495584974274561 |
| GYMSHARK TOPCO LIMITED | GB | 1 | 1 | AR16825837855879200769 |

The two one-ad entities are verification stubs. Answering "Gymshark barely advertises on Google" from them would be wrong by four orders of magnitude.

## The positional Google record, decoded by observation

A row from `advertiser-ads.list` for `AR01822115136316375041`:

```
{"1":"AR01822115136316375041",       // advertiser id
 "2":"CR02158108512327041025",       // creative id
 "3":{"3":{"2":"<img src=…>"}},      // creative payload: image tag or preview URL
 "4":1,                              // format code (observed 1 and 3)
 "6":{"1":"1769444057","2":985773000},  // first shown: unix seconds + nanoseconds
 "7":{"1":"1796883215","2":602076000},  // last shown
 "12":"Gymshark USA Inc",            // advertiser name
 "13":318}                           // a count; not documented, do not name it
```

Format code 1 came with an `<img>` payload; code 3 came with an ad-preview `content.js` URL. That is enough to render a preview link and read dates. Filter by the API's own vocabulary (`creative_format`: `TEXT`/`IMAGE`/`VIDEO`, `delivery_platform`: `SEARCH`/`YOUTUBE`) rather than mapping the numbers.

## Costs as billed, not as described

| Capability | `describe_capability` says | Billed on the run |
| --- | --- | --- |
| `google-adstransparency.advertiser.search` | 5 | 5 |
| `google-adstransparency.creative.search` | 10 | **5 per page** |
| `google-adstransparency.advertiser-ads.list` | 10 | **5 per page** |

`describe_capability` is a ceiling. `upscrape_prepare` with your actual input is the number to quote and the number to pass as `max_credits`.

## Timing traps on Google

- `advertiser-ads.list` reported `attempts: 3` and 43 seconds of processing, and billed **one** unit — the API's own retries are free, a retry you start is not. A slow page is not a second credit, and a retry you start because it looked stuck **is**.
- `creative.search` returned `total: 3` with `has_more: true` at `limit: 2`: read the `has_more` flag rather than inferring from `total`.
- `delivery_country` accepts **`US` and `DE` only**, for every entity: a GB-registered advertiser (Gymshark Ltd) has no UK delivery view either. Registration is not a filter. Say "the GB entity's ads worldwide" rather than "UK ads". A domain lookup can return zero entities (`allbirds.co.uk`) — no entity, not no ads.
- A page is a **cut of unknown total**, not "the most recently shown": two 40-row pages of Gymshark Ltd both said `has_more: false` while sharing only 18 ids, and the video-filtered page contained a row shown 201 seconds more recently than anything on the unfiltered page. Both flags and ordering understate the library.
- `fields` without `collection_path: "/items"` returns `{}` here too — the Meta warning applies to Google.
- A Google-only answer is 10 credits (entity 5 + one creative page 5) or 15 with a second cut; the 20/25/30 ladder in the skill is Meta-anchored.

## Google field codes, as far as observation goes

`4` is a format code: **1, 2 and 3 all occur** (22, 16 and 2 of 40 on one page), and the payload behind a code is not consistent — code 3 carried an ad-preview URL on one row and an `<img>` tag on another. Code 3 cross-references to Google's own `VIDEO` filter. `13` is labelled "regions where shown" by the output schema and returned values from 27 to **1,250** on the same page, so the label does not survive the data. Report dates (from `6` and `7`) and filter by Google's named vocabulary; do not name these numbers.

## What the two platforms can and cannot tell you

| Question | Meta | Google |
| --- | --- | --- |
| How long has this creative run? | yes, `start_date` | yes, `6` first shown → `7` last shown |
| How many creatives? | count the rows you read, `has_more` says more exist | `ad_count_min`/`ad_count_max` band, plus rows |
| How much money? | no — `spend` is null | no — counts only |
| Who is the advertiser? | `page_id` after discovery | `advertiser_id` after lookup |
| Which audience? | country is targeting only | `delivery_country` (US/DE) and platform (SEARCH/YOUTUBE) |

## TikTok's Commercial Content Library: a third surface, half-broken

Not in this file or in the skill until 14 December 2026, though the platform has six capabilities. Measured
that day:

| Call | Credits | Measured on 14 Dec 2026 |
| --- | --- | --- |
| `tiktok-adlibrary.advertiser.search` | **1** | `{"query": "nike", "limit": 5}` → `items[]` of `{business_id, name}`: `7587573238117498896` NIKE COM SRL, `6876453864464188162` NIKE Retail B.V., `total_items: 2`. **Sending `country` fails** `invalid_input: country is not allowed` — the schema takes `query` and `limit` only |
| `tiktok-adlibrary.regions.list` | **1** | `items[]` of `{code, name}` — AT, BE, BG, **BR**, CH, CY, CZ, … So the library is the EU set plus GB, Brazil and Türkiye; the **United States is not in it** |
| `tiktok-adlibrary.ads.report.get` | **1** | `{"advertiser_name": "NIKE COM SRL", "business_id": "7587573238117498896", "country": "GB"}` → `ad_activity{columns:[region,percent], rows:[]}` and `ad_published{columns:[date,total_count], rows:[]}`. Empty rows mean **no ads disclosed for that advertiser in that region**, not a failure |
| `tiktok-adlibrary.ad.search` | **10** | **failed twice on 14 Dec 2026** with `upstream_error: The requested data could not be retrieved` (country `GB` and `ALL`). Twenty credits bought nothing. Do not open with this call |
| `tiktok-adlibrary.advertiser-ads.list`, `ad.detail.get` | 10 each | not attempted: the keyword path that feeds them is the one that fails |

What that means for an answer:

- **TikTok is the only ad surface here that discloses by legal entity, like Google, not by page like Meta.** A
  brand's ads sit under a business entity — Nike's are under a Dutch and an Italian entity, not under "Nike".
- **The US is not covered.** "What is Nike running in the US on TikTok" has no answer from this source; say so,
  and offer Meta or Google for the US instead.
- **Start at 2 credits**, not 20: `advertiser.search` (1) then `ads.report.get` (1) either names the entities and
  says nothing was disclosed, or names them and gives you counts. Only then decide whether 10 credits on the
  creative path is worth it — and on 14 Dec 2026 it was not, because it errored.
