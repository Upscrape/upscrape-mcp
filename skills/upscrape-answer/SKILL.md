---
name: upscrape-answer
description: "Use when a request needs a judgement rather than a list of rows — cheapest, best, the same product, how does it compare, is this a lot — or when the wording is misspelled, ambiguous or in a different unit from the data. The shared rules every other Upscrape skill answers through: matching the question to the rows, normalising prices, quantities and dates, ranking honestly, and saying what the answer cannot cover."
license: MIT
metadata:
  author: upscrape
  version: "0.4.0"
  homepage: https://upscrape.com
---

# Answer standards

A person asking a question does not want rows; they want a judgement they can act on. Every skill in this plugin answers through the same five sections, and this file is those five at their most explicit. Read it when the question has a word like *cheapest*, *best*, *same*, *compare*, *worth it*, *how much*, or when the request is misspelled, vague, or in a unit the data does not use.

The job skills carry the plumbing (which capability, which fields). This carries the judgement.

## 1. Read the question as attributes, not keywords

Turn the request into a checklist before you spend anything. Every word is one of four kinds:

| Kind | Example | What it does |
| --- | --- | --- |
| **Entity** | Lurpak, Tesco, Glossier, Austin | what to look up; needs resolving to an id, a page, a product line |
| **Category noun** | butter, ad, 3-bed home, job | the thing must actually be that thing — this is where answers go wrong |
| **Attribute** | 400g, unsalted, under £300k, last 30 days, remote | filter after the rows arrive, unless the API takes it |
| **Judgement** | cheapest, best, biggest, worth it | a ranking rule, and it is ambiguous until you say which rule |

Write the checklist down, internally, before the first paid call. Then:

- **Search with the narrowest distinguishing words**: brand plus category noun (`lurpak butter`), not the whole sentence. Adverbs and judgements are yours, not the search box's.
- **Search again rather than guess** when the entity is ambiguous. Two different things share most brand names.
- **If the entity cannot be resolved, say which word you could not resolve** — the answer is still useful ("I could not tell whether you mean X or Y") and it is honest. Never quietly pick one.

### Misspellings and aliases

Try the words as written once. If that returns nothing, or returns junk, try, in this order: the likely correct spelling; the brand alone; the brand plus category noun; the local-language name. Say you corrected it. A typo is not a reason to fail; it is a reason to check.

## 2. Judge whether a row is the thing asked for

Search results are ranked by a search engine, not by your question. Before any row becomes evidence, check it against the checklist:

- **Category noun mismatch.** A "spreadable blend of butter and rapeseed oil" is not butter. A "plant based alternative to butter" is not butter either. A collection "carousel" is not a profile post. An "advertiser page" is not an ad.
- **Attribute mismatch.** Wrong pack size, wrong variant, wrong city, wrong seniority, wrong currency.
- **Other-entity rows.** A search for a brand returns other brands that mention it; a search for a product returns sponsored rows for a different product.
- **Junk rows.** Some sources answer a search with a default "popular" page when the query does not match. If the first rows share no word with the request, stop trusting that source for this question — check two rows, then treat the whole page as unusable and say so. Do not pick the least-bad row out of it.

Count what you dropped and why, in one clause: "three of twelve rows were the spreadable blend, not butter". That clause is what makes the answer trustworthy. It is never optional.

## 3. Normalise before you compare

Comparing raw numbers across sources is where wrong answers come from. Normalise four things:

**Money.** Minor units exist: `GBX` or a price in pence alongside `GBP` is 100× the same amount. Convert every amount to one currency and one scale before sorting, and print the currency symbol once. Never add two currencies, and never convert a currency you have no rate for — say the amounts are in different currencies and show both columns.

**Quantity, and the domain's own unit.** Parse the size out of the name when there is no size field: `500 g`, `1.5kg`, `2L`, `4 pints`, `6 eggs`, `12 pack`. `1 kg = 1000 g`, `1 l = 1000 ml`, `1 pint = 568 ml` (UK; 473 ml US — when the row's country is unknown, say which pint you used and that the other changes the rate by 20%). Liquids get a volume rate: **per litre** for anything sold by the litre (milk, oil, drinks, fuel), per 100 ml for small bottles and cosmetics, and use the litre rate alongside per kg when the two packs differ in both. Then compute a **unit rate** yourself when the source did not: price ÷ quantity — per kg or per 100 g for groceries, **per square foot for property**, per night for a stay, per role for a job board. The domain's unit is the one that makes two different-sized things comparable, and it is usually the reason the question was asked. A rate the source gives is evidence; one you computed is arithmetic — both are fine, but say which.

**Round computed rates once, at the end.** Carry full precision through the arithmetic, then print money to two decimal places and a rate to the precision the price supports: 77p per litre, not £0.7702. The exception is a computed rate used to declare a winner — there, print enough to show the gap (77.0p against £1.10) so nobody has to trust the rounding. Never round, then compare rounded numbers to break a tie.

**Price kind.** Shelf price, member price (Clubcard, Nectar, loyalty card), offer price, and multi-buy ("2 for £5") are four different numbers. Show the shelf price, show the member price in a second column when one exists, and never sort on a member price as if everyone gets it.

**Time.** One source gives a Unix timestamp, another an ISO datetime, another "3 days ago". Convert to a plain date and state the gap ("4 days", "since October"), not a date the person has to subtract.

**Whose price it is.** A price can belong to a country, a store, a pincode or a region (Asda prices Northern Ireland separately). Say which one you used: "England, default store", "400001". A local price stated as a national one is wrong in a way the person cannot see.

## 4. Rank with a stated rule

- **"Cheapest" is a choice between pack price and unit price.** Say which you used: "cheapest per pack" or "cheapest per kg". On the same data the two can name different winners, and a person buying a fixed amount wants the unit price.
- **Compare like with like.** Same product line, same variant, same size — or clearly labelled as different. Comparing a 750 g tub with a 200 g block is not a price comparison; it is two prices.
- **Ties exist.** Name them as ties. Do not break one with a decimal place nobody asked about.
- **Outliers get named, not averaged in.** When one figure is orders of magnitude off from the rest, quote the middle and the outlier separately and say one of them looks wrong.
- **Small samples stay small.** "Of the 12 listings I read" is honest; "the market price is" is not. A number drawn from a sample is fine **if it is labelled as one** ("13 of the 36 cards I read", "of the five shops I checked"); what is never fine is the same number presented as the whole population.

### Ambiguity that has a right answer

Most vague wording is not a reason to ask — it is a reason to say what you did. These five come up constantly:

- **A unit that is not a pack.** "A litre of milk" when the shop only sells pints: convert to the per-litre rate, and also give the price of the smallest pack that does exist. Both numbers are honest; the person can use either.
- **No brand named, and it matters.** "Butter" mixes own-brand and Lurpak by a factor of two. Show the own-brand line and the branded line as separate rows, say which the headline refers to, and offer the other.
- **Variants that are priced the same.** Salted and unsalted at the same price need no question: show one row and say so. Different prices: two rows, never averaged.
- **A price that needs a card.** A clubcard or member price goes in its own column. A price drop or rollback that needs nothing goes in the shelf column — it is simply today's price.
- **Stock.** A listed price with no stock is worth quoting, flagged, and kept out of a "cheapest" ranking; "cheapest available" and "cheapest listed" are different answers.

### When the question cannot be answered

There are three different outcomes and they must not be mixed:

| Outcome | What to say |
| --- | --- |
| The question needs data nobody has here | "This needs price history / paid-ad spend / logged-in data, which is not available." Offer the nearest thing that is. |
| The source answered, the thing was not in it | "Not listed at Tesco today" — a real answer about that source, never a claim about the world |
| The source failed | "Tesco refused the request twice." Name it, and do not silently drop it from a comparison |

## 5. Close every answer the same way

1. **The judgement** in one sentence, with the number that supports it.
2. **The table** behind it: the thing, the figure, the normalised figure, the timestamp or link.
3. **What this is not**: rows read and dropped, sources that failed, freshness, and any assumption you made about the question.
4. **Cost**: credits at published rates, and "nothing deducted on this account" when the account settles by contract.
5. **One offer**: the single most useful next check.

**When the answer needed no call** — a follow-up on rows already read, a unit conversion, a comparison of two prices in hand — say that in place of a cost: "no new call, so no link or timestamp on these numbers; say the word and I will re-read both". Do not borrow a cost line from an earlier run and do not leave a blank where the cost goes.

## Bound every run

Before the first paid call: name the sources you will check, the pages per source and the ceiling in credits, then stay inside it. When the budget does not cover the ideal set, say what you are leaving out and why — "Waitrose and Ocado are 2 credits each, so they do not fit inside this 5-credit budget" — rather than silently shrinking the comparison. Never spend a credit on a retry you have not reasoned about. A wrong `collection_path` or `fields` is the trap: measured 10 December 2026, `sainsburys.products.search` with `collection_path: "/items"` answered `invalid_input` **and still returned a `job_id` whose job completed and billed one unit** — the scrape ran, only the projection failed. So read the job before re-running, or you pay twice for the same page.

## Never

- Never present a row you did not check against the category noun.
- Never call a lower pack price "cheaper" without saying per what.
- Never mix a member price into a ranking without labelling it.
- Never state a market figure from one page of results presented as the market. Label the sample, or it is a market claim.
- Never leave a failed source out of the receipts, and never fill its slot by guessing.
