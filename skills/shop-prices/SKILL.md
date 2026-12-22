---
name: shop-prices
description: Use when someone asks what something costs at a shop, which supermarket is cheapest, whether a price has changed, or how the same product compares across stores. Covers UK grocery (Tesco, Asda, Sainsbury's, Aldi, Lidl, Iceland, Morrisons, Waitrose, Ocado), Indian quick commerce (Blinkit, JioMart, Swiggy Instamart) and Indian pharmacy (PharmEasy).
license: MIT
metadata:
  author: upscrape
  version: "0.6.1"
  homepage: https://upscrape.com
---

# Shop prices

Answer what a thing costs, and where it is cheapest, without the four mistakes that make price answers wrong: comparing a spread with butter, comparing a 600 g tub with a 250 g block, treating a clubcard price as the price, and quoting a shop whose search returned junk.

Read `references/semantics.md` before your first comparison — it holds the measured per-shop fields, the unit arithmetic and the traps, with live numbers — and `references/sources.md` for the per-shop capability, the working input, the array the rows sit in, the exact fields and the measured timings. Read the `upscrape-answer` skill too when the request carries a judgement, a misspelling or a unit the data does not use.

## Before you answer

Read `upscrape-answer` for the rules this skill answers through: attributes, matching rows to the question, normalising, ranking, and closing with what you could not cover. The rest of this file is what is specific to prices.

## Which question is this?

| They asked | The rule | What the answer contains |
| --- | --- | --- |
| "How much is X at Y?" | one product, one shop | price, pack size, unit price, offer if any |
| "Which shop is cheapest for X?" | same product, several shops | shelf price and **per-kg/per-litre** price, with the ranking rule named |
| "Is X cheaper at A or B?" | two shops | both prices, the gap, and whether the packs match |
| "What's on offer?" | one shop, offer filter | only rows with a real offer, member prices labelled |
| "Is X worth it / has it gone up?" | needs history | say price history is not available; offer a saved watch instead |
| "What's a week of X worth?" | a basket | itemise, total, and name what you could not price |

If the question does not fit, answer the closest rule and say what you assumed.

## Ask first, but ask little

1. **Where?** — a country is enough for UK chains (they serve one market); an Indian quick-commerce price needs a **pincode**, and it changes the price and the stock, so ask for it or use the one they gave.
2. **Brand or own-brand?** — only when it changes the answer. "Butter" across shops mixes Lurpak with own-brand, which is not a comparison; "cheapest butter" is a fair question but the answer must say which the winner is.

Do not ask about size, budget or dietary needs; read them off the request or handle them after the rows arrive.

**When the person names no shop**, check these five in this order, one page each: Tesco, Asda, Sainsbury's, Iceland, Aldi — all 1 credit, and between them they carry the pack sizes and unit prices a comparison needs. **Morrisons works again** (re-measured 14 Dec 2026: `{"query": "milk"}` returned rows with `name`, `price`, `brand`, `available`, `rating`, `url` in 0.7s for 1 credit; the 10 December junk was temporary), so it is a sixth 1-credit shop and a fair sixth column. Lidl is 1 credit and does return `price`, `pack_size` and `unit_price`, but its search does not honour the query — `semi skimmed milk` came back with chocolate chips, brandy cream, flaked almonds and mixed peel (SUP-F94CFD98) — so treat Lidl as unusable for a comparison until that is fixed, and say why. Waitrose and Ocado cost 2 credits each (quoted 15 Dec 2026, down from 10 on 9 Dec), so offer them as an extra page rather than automatic columns. In India: Blinkit first (**2 credits, and it needs a pincode or coordinates** — see below), then JioMart (1, but its search returned junk on 10 Dec), then Instamart (5) only if asked, and PharmEasy (10) only for a medicine question.

## What this costs

Tesco, Asda, Sainsbury's, Aldi, Iceland, Morrisons and JioMart are **1 credit a call**; Asda and Sainsbury's charge per 12 results (one page minimum, so one page = 1). Blinkit **2** (its 1-credit calls are categories, ETA and location; the product search bills 2), Swiggy Instamart 5, Waitrose and Ocado **2** (quoted 15 Dec 2026), PharmEasy and the other pharmacies 10. A five-shop UK comparison is 5 credits; say the number before starting, and **keep one credit in reserve for a retry**. Adding Morrisons makes it 6, which is still inside a 7-credit budget. PharmEasy's search is 10 a call, so a chemist question is one shop and one call, not a comparison.

Price every call with `upscrape_prepare` — the shop's own default can be several pages. A failed call is not billed. On a contract account the run shows its units and `credits_charged: 0`; say "N credits at published rates, nothing deducted on this account", never "free".

## Steps

1. **Write the checklist**: entity (brand or none), category noun (butter, milk, butter *not spreadable*), attributes (size, variant, organic), judgement (cheapest per what).
2. **Search each shop** with brand + category noun, one explicit small page. Use the capability's own path for the rows — `/items` for Tesco, Asda, Iceland and Morrisons, `/products` for Sainsbury's, Aldi, Swiggy Instamart and PharmEasy, `/results` for Blinkit and Zepto, `/normalized/products` for JioMart. A pincode goes in the input for Indian shops; **Blinkit rejects a bare query** and wants exactly one of `query` + `pincode`, `query` + `location_query`, or `query` + `latitude` + `longitude`. A wrong path comes back as `invalid_input` **attached to a job that still completed and was billed**, so read the job with the right path before spending again.
3. **Check the rows against the checklist** before anything else, using `references/semantics.md`: drop the spreadable blends and plant-based alternatives from a butter question, drop other brands, drop sponsored rows. Keep count of what you dropped.
4. **If a shop's rows share nothing with the request**, treat that shop as broken for this question: one retry, then name it and leave it out of the comparison. Morrisons did exactly this on 10 December 2026 — a `lurpak` search returned stickers, grapes and eggs — and worked again on 14 December, so a shop can be having a bad day rather than being dead: re-test before writing it off in a later answer.
5. **Normalise**: one currency, sizes parsed out of the name where there is no size field, unit price computed when the shop does not give one, `GBX`/pence divided by 100.
6. **Rank** by the rule the question needs — per pack or per kg, shelf or member price — and say which. Ties are ties; a clubcard price is a second column, never the headline.

## Reading the answer

- **Cheapest per pack and cheapest per kg are different winners.** Measured on Lurpak, 10 Dec 2026: cheapest pack was Asda's 250 g spreadable at £2.80 (£11.20/kg); cheapest per kg was Iceland's 600 g at £4.50 (£7.50/kg). Both true — and both are spreads, not butter.
- **Butter and spread are the two answers, not one.** The same day, Lurpak *butter* 200 g was £1.80 at Asda (£9.00/kg), £2.70 at Iceland, £2.80 at Tesco, £2.95 at Sainsbury's. A spread question and a butter question have different winners, so name which you answered.
- **Big is not always better per kg**: Sainsbury's 750 g at £7.50 is £10.00/kg, worse than Asda's 400 g at £8.93/kg.
- **Only same-size rows are a direct comparison**; everything else needs the per-kg figure to mean anything.
- **"Not listed" and "broken" are different answers.** Aldi answering with the brand but no butter in that line is a real "not listed"; a page of unrelated products is a broken search. Do not merge the two.
- **Own-brand is a different product**: "Tesco British Butter, Salted 250g" and "Lurpak … 250 g" both exist and their prices are not a comparison of the same thing.
- **A shop's price is not a market price.** Quote "of the shops I checked", list them, and say which shops have no listing.

## When a source fails

- A pending `job_id` is not a failure: wait `poll_after_ms` (about ten seconds if absent) and read it again; never restart a run that is still going.
- An `invalid_input` reply can still carry a **completed** job — read the job before believing the error, then fix the input once.
- A cut answer (`result_complete: false`) is normal for a shop page: read it back with the same `collection_path` and only the fields you need. Morrisons rows carry image srcsets big enough to truncate a page on their own; drop `/images` from the projection.
- One retry with a new operation key when the error asks for one; then name the shop that failed. A failed shop is **not** a zero price and not an absence of stock.
- **A priced row that cannot be bought** is quoted with its stock flag and kept out of the ranking: "Asda 180 g, £2.47, out of stock". Blinkit disagrees with itself (`is_sold_out: false` beside `stock_status: "out_of_stock"`), so trust `available` and `inventory` there.
- **A sponsored row of the product you asked for is still that product** — keep it and say it was a paid placement; only rows for a *different* brand get dropped.

## How to answer

1. One sentence with the winner and the number, and the rule you used: "Cheapest per kilo is Iceland's 600 g at £4.50 (£7.50/kg); cheapest pack is Asda's 250 g at £2.80."
2. A table: shop, product as named, pack, shelf price, member price, per kg/l, link.
3. The receipts: **Checked** (shops, rows read, rows dropped and why, pincode if Indian), **Couldn't get** (shops that failed or were unusable), **Cost**, **Next** (one offer: the same basket next week, or the same product at the shop that was missing).
4. Never present a shop's absence as "not sold anywhere".

## Never

- Never rank without saying per pack or per kg.
- Never let a spread, "lighter", plant-based or own-brand row into a branded butter comparison.
- Never quote a clubcard or Nectar price as the price without saying a card is needed.
- Never mix rupees and pounds, or pence and pounds, in one table.
- Never average shop prices into a "market price" from one page each.
