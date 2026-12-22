# Shop prices: exact calls

First verified against the live API on 9 December 2026; later re-measurements are dated inline. Costs are credits per request.

## UK supermarkets

| Shop | Capability | Input | Array | Notes |
| --- | --- | --- | --- | --- |
| Tesco | `tesco.products.search` | `{"query": "semi skimmed milk"}` | `items` | 1 credit; fields `name`, `price` (bare number, the shelf price), `unit_price`, `unit_of_measure`, `promotions` (Clubcard offers, with `description`), `available`, `brand_name`, `url`, `total`, `has_more`; **`clubcard_price` exists but repeats the shelf price — the real Clubcard price is only in `promotions[].description` (Baileys 1L, 10 Dec: `price: 22.75`, `clubcard_price: 22.75`, promotion `"£10.00 Better than Half Price Clubcard Price"`)**; no `pack_size` (the size sits inside `name`); supports `page`; a page is up to 12 but came back with 8 of `total: 1033` |
| Asda | `asda.products.search` | `{"query": "semi skimmed milk", "include_raw": false}` | `items` | 1 credit a page; `pack_size`, `price` (bare number) with `currency`, `price_per_uom`, `price_per_uom_value`, `price_per_uom_unit`, `offer` (`List`/`Dropped`/`Rollback`), `was_price` (only when higher), `prices_by_nation`. There is no `promotions` field. `include_raw: true` is the default and adds a large raw Algolia block; even with it false a 12-row answer can still truncate at the message limit, so read the cut response back with `/items` and `fields`. Prepare also defaults `store_id: "4565"`, `hits_per_page: 12`, `active_only: false` |
| Sainsbury's | `sainsburys.products.search` | `{"query": "semi skimmed milk", "page_size": 12}` | **`products`** | 1 credit; price is `{"amount", "currency"}`; `pack_size`, `unit_price`; envelope `products`, `count`, `total`, `has_more`, `next_page`, `page_size`, `omitted`. **`/items` is refused as `invalid_input` on this shop** (10 Dec) |
| Aldi | `aldi.products.search` | `{"query": "semi skimmed milk"}` | `products` | 1 credit; note the array is `products`, not `items` |
| Iceland | `iceland.products.search` | `{"query": "semi skimmed milk"}` | `items` | 1 credit; `pack_size`, `member_prices` |
| Waitrose | `waitrose.products.search` | `{"query": "semi skimmed milk", "limit": 12}` | `items` | **2 credits** (quoted 15 Dec 2026; it was 10 on 9 Dec); price is `{"amount", "currency"}`; `sponsored` flag exists, ignore sponsored rows when picking a match |
| Ocado | `ocado.products.search` | `{"query": "milk"}` | `items` | **2 credits** (quoted 15 Dec 2026; it was 10 on 9 Dec); paging uses `page_token` |

Measured on 9 December 2026, one item: Tesco 2s, Asda 1s, Sainsbury's 21s, Waitrose 4s, Aldi 3s, Iceland 26s, Ocado 2s. All returned a 12-row page; Tesco also reports `total: 28` for "semi skimmed milk", so a page is 12 of 28, not the whole catalogue.

Re-checked on 10 December 2026: Tesco 1.8s and Asda 0.4s for the same query, both 1 credit, both `items`.

## India quick commerce

| Shop | Capability | Input | Array | Notes |
| --- | --- | --- | --- | --- |
| JioMart | `jiomart.products.search` | `{"query": "milk"}` | `items` | 1 credit; 7 items for "milk"; prices inside `_custom_json`/`discount` fields, read `discount` and the price fields on the item |
| Blinkit | `blinkit.search` | `{"query": "milk", "location_query": "110001"}` | `results` | 2 credits; `location_query` is a pincode or area name; 18 results in 6s |

## India pharmacy

| Shop | Capability | Input | Array | Notes |
| --- | --- | --- | --- | --- |
| Apollo | `apollo-pharmacy.search.products` | `{"query": "paracetamol"}` | `products` | 10 credits; `mrp`, `price`, `prescription_required`, `availability` |
| Netmeds | `netmeds.search.products` | `{"query": "paracetamol"}` | `items` or `products` | 10 credits; read whichever array holds objects with `name` and `price` |
| PharmEasy | `pharmeasy.search_products` | `{"query": "paracetamol"}` | `products` | 10 credits; `entity_type`, `subtitle` |
| Tata 1mg | `tata-1mg.search.products` | `{"query": "paracetamol"}` | `items` | 10 credits; `mrp`, `price`, `discount_percent` |
| NPPA (price ceiling, not a shop) | `nppa.search.formulations` | `{"query": "paracetamol"}` | `items` | 1 credit; government ceiling price, `ceiling_price`, `pack_price` |

NPPA is the reference point for "is this pharmacy overpriced", not a place to buy. Name it as the government ceiling when quoted.

## Cut, with the measurement

| Source | Measurement | Why it is out |
| --- | --- | --- |
| Swiggy Instamart | 26–28 products when it settles, but 15s one attempt and 90s+ on three others, coming back `running` after 45s | Past ChatGPT's 60s tool-call limit (Claude allows 240s). Re-test before re-adding |

## Do not use

| Source | Why |
| --- | --- |
| Lidl | Returns unrelated products (the query is not honoured) |
| Zepto | No working product search |
| Flipkart Minutes | Requires a full saved delivery address |
| Amazon for groceries | Currency flips per request; if someone insists, run `amazon.products.search` on its own and state the currency it returned |

Morrisons sat on this list on 10 December 2026 and answered correctly on 14 December (row below), so treat these as last-measured verdicts: re-test before writing a shop off in a later answer.

## Re-measured 14 December 2026: four shops, exact shapes

Each row below is a live call made that day. Timing is the reply's own `duration_ms`.

| Shop | Capability | Input | Credits | Array and fields |
| --- | --- | --- | --- | --- |
| Morrisons | `morrisons.products.search` | `{"query": "milk"}` | **1**, 0.7s | `items[]`: `name`, `price`, `brand`, `available`, `rating`, `image`, `images`, `is_new`, `product_id`, `retailer_product_id`, `url`; envelope `has_more`. **Works** — the 10 Dec "stickers, grapes and eggs" answer did not repeat |
| Blinkit | `blinkit.search` | `{"query": "milk", "pincode": "400001"}` | **2**, 5.6s | `results[]`: `name`, `price`, `mrp`, `discount_percent`, `discount_text`, `unit`, `quantity`, `price_per_unit`, `price_per_100_unit`, `currency`, `rating`, `rating_count`, `available`, `is_sold_out`, `is_sponsored`, `fulfillment`, `variant_options[]` (each with its own `price`/`mrp`/`pack`), `location`, `product_url`; envelope `count`, `limit`, `has_more`, `partial`, `pages_fetched`. **A bare `query` is rejected**: send exactly one of `query`+`pincode`, `query`+`location_query`, or `query`+`latitude`+`longitude` |
| Swiggy Instamart | `swiggy-instamart.products.search` | `{"query": "milk", "pincode": "560001"}` | **5**, 19.2s | `products[]`, plus `available_filters.facets{brand[], rating[], type[]}` and `available_filters.sorts[]` (relevance, `price_low_to_high`, `price_high_to_low` …), `next_offset`, `pagination_status`, `has_more`. Slow: nineteen seconds for one page |
| PharmEasy | `pharmeasy.search_products` | `{"query": "paracetamol"}` | **10**, 2.7s | `products[]`: `name`, `price`, `mrp`, `discount_percent`, `currency`, **`availability`** (`"available"` / `"not_available"`), `prescription_required`, `molecule_name`, `manufacturer`, `entity_type` (2 = medicine, 6 = lab test), `slug`, `url`; envelope `page`, `start_page`, `end_page`, `has_more`, `limit`, `pages_fetched`. **A lab test is not a product** — filter `entity_type` before quoting, because the first row of the paracetamol search was a "Monsoon Fever Profile" |

Not usable as measured:

- **Zepto.** `zepto.catalog` with `{"pincode": "400001"}` completed after 27s for **4 credits** and returned `count: 0` with a cursor — a storefront browse that found nothing to browse. The 1-credit `zepto.location` / `zepto.eta` calls are outside a price question. Do not spend 4 credits on it without a category path, and say it is untested rather than dead.

Two pricing notes that moved:

- **Blinkit's product search is 2 credits, not 1.** Only `blinkit.categories`, `blinkit.eta`, `blinkit.location`, `blinkit.product` and `blinkit.promotions` are 1.
- **PharmEasy is a chemist, not a supermarket.** A medicine question is one 10-credit call; do not fold it into a grocery comparison, and check `availability` before quoting a price, because an unavailable row still carries its `mrp`.
