# Product matching and price normalisation, measured

Every number here came from a live call on 10 December 2026 with the query `lurpak` (and `salted butter`), one page each. The point of the file is that the same product is described six different ways by six shops, so nothing can be compared until it is normalised.

## What each shop returns for the same brand

| Shop | Rows live at | Brand field | Size field | Unit price | Traps |
| --- | --- | --- | --- | --- | --- |
| Tesco | `/items` | `brand_name` (`TESCO`, `CRAVENDALE`, `Arla`) — present, so do not pattern-match names | none — size is in the name (`… 750g`) | **yes**: top-level `unit_price` (0.77) + `unit_of_measure` (`litre`, `kg`) | `promotions[].unitSellingInfo` is the **Clubcard** unit price (£6.67/kg where the shelf unit price is £8.33/kg), so never rank on it. A `clubcard_price` field exists but repeats the shelf price. **Corrected 10 Dec: an earlier version of this file said Tesco has no unit price and told you to use `unitSellingInfo` — both were wrong** |
| Asda | `/items` | `brand` = `Lurpak`; the name usually drops it ("Slightly Salted Spreadable Blend of Butter and Rapeseed Oil 750g") but not always ("Lurpak Slightly Salted Butter 200g"), so match on `brand` and never on the name alone | `pack_size` = `750G`, uppercase | **yes**: `price_per_uom` text (`77.0p/LT`) and `price_per_uom_value` numeric (0.76991) | `offer: "List"` means no offer; a price drop shows as `offer: "Dropped"` with `was_price`. A `Dropped` row can have no `was_price` at all |
| Sainsbury's | `/products` | **`brand` is `null` on every row, big brands included** (nine Lurpak rows all null) — match on the name | `pack_size` = `250g` | `unit_price.amount` + `unit` (`per_kg`) | member prices are a separate `member_prices` array plus a `promotions[]` row with `type: "member"` and `for_amount`; no salted Lurpak block on 10 Dec, only unsalted |
| Iceland | `/items` | `brand` = `Lurpak` | `pack_size` = `600g` | `unit_price.amount` + `unit` | carries a 600 g that Asda also lists but not always in stock; pack-size coverage differs by shop and by day |
| Aldi | `/products` (not `/items`) | `brand` = `LURPAK`, uppercase | `pack_size` = `500 g`, with a space | `unit_price.amount` + `unit` | `available` is `null`, not `true`; an `invalid_input` reply can still carry a completed job |
| Lidl | **1 credit, fields present, query broken** — `price`, `pack_size`, `unit_price` all returned, rows at `items`; `semi skimmed milk` returned a Christmas baking range (SUP-F94CFD98), so do not compare on it | | | | |
| Morrisons | `/items` | `brand` = `Morrisons` / `Cravendale` etc. | none — size in the name | a nested `price` object with `current` and `unit`, plus an i18n `label`, not a unit | its search **ignored the query on 10 Dec** (`lurpak` and `salted butter` returned the same 12 unrelated products: stickers, grapes, eggs) and **worked again on 14 Dec** (`milk` returned real rows in 0.7s), so re-test before writing it off. Unit prices also arrive in `GBX` (pence) on some rows |
| Blinkit | `/results` (not `/products`) | `brand` field | **not in the name**: `quantity` 100 + `unit` "g" + `variant` "100 g" | `price_per_unit` (0.66) and `price_per_100_unit` (66) | rupees, pincode-bound; sponsored rows come first and can be another brand; `is_sold_out`, `stock_status`, `available` and `inventory` can disagree — trust `available`/`inventory` |
| JioMart | `/normalized/products` (nested) | `brand` | varies | varies | on 10 Dec it answered `amul butter` with 140 almond-butter and body-butter rows and no Amul, twice — re-test before using it; its rows say `availability_scope: "national_catalog"`, so the pincode changes little |

`collection_path` is not the same across shops: `/items` for Tesco, Asda, Iceland and Morrisons; `/products` for Sainsbury's and Aldi; `/results` for Blinkit. The wrong one is refused — but **the refusal arrives as `invalid_input` on a job that then completes and is billed**, so read the job before re-running, or the same page is paid for twice.

## The trap that matters most: the category noun

A search for butter returns four different products:

| What the row says | What it is | Compare with real butter? |
| --- | --- | --- |
| "Slightly Salted Butter 200g" | butter | yes |
| "Slightly Salted Spreadable Blend of Butter **and Rapeseed Oil** 400g" | a spread, about 60% butter, cheaper per kg | no |
| "Lighter Spreadable" | spread, reduced fat | no |
| "Plant Based Alternative to Butter" | margarine | no |

So "cheapest butter" answered without this check picks a **spread** and is wrong. The same shape of trap exists on every platform with variants: "refurbished" vs new, "renewed", "mini" vs full size, "sample", "twin pack". Always reconcile the category noun and the variant words before ranking.

## Unit price: the only fair comparison

The live shelf prices for Lurpak spreadable on 10 Dec 2026, per shop and pack:

| Shop | Pack | Shelf | Per kg |
| --- | --- | --- | --- |
| Asda | 250 g | £2.80 | £11.20 |
| Tesco | 250 g | £3.15 | £12.60 |
| Sainsbury's | 250 g | £3.15 | £12.60 |
| Asda | 400 g | £3.57 | £8.93 |
| Tesco | 400 g | £4.25 (£2.75 Clubcard) | £10.63 (£6.88 on card) |
| Sainsbury's | 400 g | £4.25 (£3.00 Nectar) | £10.63 |
| Iceland | 400 g | £4.25 | £10.63 |
| Aldi | 500 g | £4.19 | £8.38 |
| Tesco | 500 g | £4.19 | £8.38 |
| Iceland | 600 g | £4.50 | £7.50 |
| Asda | 600 g | £2.95 (out of stock that day) | £4.92 |
| Asda / Tesco / Sainsbury's | 750 g | £6.98 / £6.25 / £7.50 | £9.31 / £8.33 / £10.00 |

Read that table as the lesson it is:

- Cheapest **pack in stock** is the 250 g at Asda (£2.80); cheapest **per kg in stock** is the 600 g at Iceland (£7.50). Asda's 600 g is cheaper per kg (£4.92) but was out of stock, so "in stock" is part of the sentence, not a footnote. Different answers, all correct, so the question has to be answered with the rule named.
- The same pack can appear twice in one shop: Iceland's 600 g is listed as both standard and "Lighter" at £4.50, so the cheapest line is a tie between two variants — say so, or show both.
- **Every row in this table is a spreadable blend, not butter.** They are here because they are what a `lurpak` search returns, and because the same packs at the same shops are the cleanest way to show the per-kg arithmetic. Never carry a number out of this table into a butter answer.
- Big packs are not automatically cheaper per kg: Sainsbury's 750 g is the worst per kg on the table.
- Only Iceland's 600 g and Aldi's/Tesco's 500 g are like-for-like at that size; the rest need the per-kg conversion to mean anything.
- Nothing here is a normal price at one shop either: the 400 g is £3.57 at Asda, £4.25 at three others and £2.75 with a Tesco card.

### Normalising by hand

- `GBX`, or a price with `currency: "GBX"`, is pence: divide by 100 before comparing. A Morrisons unit price of `27.9` GBX each is £0.279.
- Sizes in names: `750g`, `1.5kg`, `2L`, `500 ml`, `4 pints` (= 2.27 l), `6 eggs`, `12 pack`. Uppercase `750G` is grams, not gigabytes; `400G` on Asda is grams.
- Per-item vs per-kg are different units. Comparing eggs per item with butter per kg is meaningless; compare within a category.
- Compute the unit price yourself when the shop omits it: price ÷ (size in g) × 1000 for £/kg, or × 100 for pence per 100 g. Say when you computed it.

## Member and offer prices

- **Tesco Clubcard**: only in `promotions[].description` as text (`£5.00 Clubcard Price`). The `price.afterDiscount` field repeats the shelf price, so reading it as the Clubcard price is wrong.
- **Sainsbury's Nectar**: `member_prices[]` and a `promotions[]` row with `type: "member"`. Use `for_amount` **when it is present**, and fall back to `member_prices[0].price.amount` when it is `null` — measured 10 Dec, the Baileys Original 1L had `for_amount: null` beside `member_prices[0].price.amount: 10` and `description: "Better than Half Price with Nectar"`, so the field-only rule finds no price for the shop's headline offer.
- **Promotion dates decide whether a price exists yet.** Sainsbury's promotions carry `start` and `end`; that same £10 Nectar price had `start: 2026-12-11`, one day after the read, so it is not a price anyone can get today. Tesco's Clubcard promotions carry no dates at all, which means the card price is unverifiable rather than current — say so. Any "this week" question reads `start`/`end` before it quotes a member price.
- **Asda**: `offer: "List"` means no offer. Anything else in `offer` is worth reading, and `was_price` sits beside the current price.
- Rules: show the shelf price as the price, the member price in its own column, and never rank on a member price without saying a card is needed.

## Real butter prices, the same day

Lurpak **butter** (not the spread), 200 g, 10 Dec 2026: Asda £1.80 (Rollback, was £2.47) = £9.00/kg · Iceland £2.70 = £13.50/kg · Tesco £2.80 = £14.00/kg · Sainsbury's £2.95 (unsalted) = £14.75/kg. Asda wins on both pack and per kg, and the Rollback needs no card, so it belongs in the shelf column. Tesco and Asda price salted and unsalted identically, so one row or two changes nothing — say which you showed.

## Not listed is not broken

Two different empty answers, and they are not the same sentence:

- **The shop answered with the brand but none of the category** — Aldi returned two Lurpak *spreadable* tubs and no Lurpak butter. That is "not listed at Aldi today", a real answer, and it is fine to say Aldi has no butter in this line.
- **The shop answered with nothing to do with the request** — Morrisons' stickers and grapes on 10 December. That is "the search is broken", and the shop leaves the comparison with its reason named.

## A source that answers with junk

Morrisons answered `lurpak` with Disney stickers, blueberries, eggs and grapes — the same 12 rows it gave for `salted butter`, so the query never reached the product search. It answered `milk` correctly again on 14 December 2026, four days later. The correct behaviour:

1. Check two rows against the request. If they share nothing with it, the source is broken for this question.
2. Do **not** pick a plausible row out of the junk.
3. Name it in the answer: "Morrisons' search returned unrelated products today, so it is not in this comparison."
4. One retry with the same input is allowed (it may be transient); a second identical answer means the source is wrong, not unlucky.

## India: the same rules, other units

Blinkit, JioMart and Swiggy Instamart return rupees, and Blinkit puts **sponsored** rows first — a search for `amul` led with Country Delight butter at ₹75. Pincode is required and changes price and availability, so state it ("400001, Fort, Mumbai"). Packs are in g/ml and the same unit-price arithmetic applies; Instamart costs 5 credits a call against 1 for Blinkit and JioMart, which is the whole reason to normalise before spending more.
