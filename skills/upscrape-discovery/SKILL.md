---
name: upscrape-discovery
description: Use when a request needs live data from a website and it is not obvious which Upscrape capability answers it, when a capability's input or price is unknown, or when someone asks whether a platform, country or kind of data is covered. Finds the capability, reads its real input schema and quotes its price before anything runs.
license: MIT
metadata:
  author: upscrape
  version: "0.4.0"
  homepage: https://upscrape.com
---

# Find the right capability

Upscrape is a catalogue of capabilities, not one scraper. Every request is answered by exactly one capability id, so the job is to find that id, read its real input schema, and know its price before you run it.

The three tool steps are free — search, describe, prepare. The fourth section is a static coverage table. Nothing is charged until `upscrape_execute` succeeds.

## 1. Search by the request, not by the site

Call `upscrape_search_capabilities` with the words the person used, and search by **platform name** first.

- `query: "tesco milk price"` beats `query: "grocery"`.
- `platform: "tesco"` narrows to one site. `category` takes one of exactly six values: `commerce`, `social`, `web`, `events`, `ads`, `records`. There is no `grocery`, `jobs`, `maps` or `travel` category; asking for one returns nothing.
- **Brand names work, market words do not.** Measured: `"Indian grocery app product prices"` returned UK grocers and no Indian platform, and `"grocery prices India pincode"` returned Netmeds and Instamart while missing Blinkit, Zepto and JioMart, which search found immediately by name. So when the person names a market and you do not know a brand, get one from the coverage table below (or their own words) and search that name. Treat a country word as a weak signal that can flood page one with the wrong market — never as a filter.
- No query at all lists the catalogue, which is how to answer "do you have X".

Each result gives the capability id, the platform, the price in credits, the timeout, and — for the closest matches — the input schema and an example input. Read those before going further.

Search returns the strongest matches, not everything. If nothing fits, try the person's own wording once, then the platform name alone, then say it is not covered. Do not run a nearby capability to improvise an answer.

## 2. Read the schema

Call `upscrape_describe_capability` with the id. It is free and returns the full JSON Schema, the example input, the timeout, the price and whether the capability supports paginated collection.

Read the **input** schema in this order:

1. Which fields are required. Nothing else can be sent by guesswork.
2. The shape of each field — a URL or a username, a country code, a pincode, a page number.
3. Any bound: `maximum`, `minimum`, `enum`, `maxItems`.

Then read the **output** schema, which is the half that answers "what can I actually see". A question like "can you see sold prices on eBay" is answered by a field in the result (`sold`, `sold_date`), not by any input, and describe returns both schemas for free. Skipping this produces a confident no when the answer is yes.

**A platform hit is not a capability hit.** Search matches platforms, so "eBay" appearing in the results says the site is connected, not that the thing asked for exists there. Measured 10 December 2026: eBay has seven capabilities — store, store inventory, deals, two kinds of item promotions, product reviews, seller feedback — with **no keyword listing search and no sitewide sold-price search**; the price-bearing listing feed is `ebay.store.items.list`, which needs a store id you do not have. Say which capability answers the question, or say the capability is missing, even when the platform is present. If the one that answers it is slow, say it comes back as a `job_id` you read with `upscrape_get_job_result` rather than in the first reply — `ebay.store.items.list` is one of those.

Never assume a control the schema does not advertise. Paging, page size and result counts differ per platform: one platform ignores `limit` and returns a fixed page, another caps at 24, another pages by offset with a cursor. If the field is not in the schema, it does not exist for that capability. If the schema does have it, use its own default rather than inventing a number.

## 3. Validate and price

Call `upscrape_prepare` with the capability id and the input. It is free and returns one of:

- **ready**, with the exact price for that input and an `operation_key` to reuse,
- the fields that are missing or invalid, which is the cheapest possible way to learn a request is wrong.

Quote that price to the person in one line before the first paid run. Do not quote a price from this file, from search results or from memory — prices vary by input and change.

## 4. What the catalogue covers

82 platforms and 589 capabilities today, grouped as:

| Family | Examples |
| --- | --- |
| Commerce and marketplaces | Amazon, Flipkart, Meesho, IKEA, Uniqlo, Pepperfry, Tata CLiQ. eBay is listings **inside a named store** only (`ebay.store.items.list`, 5 credits per 12 results): no sitewide keyword search and no sold-price search |
| Grocery and quick commerce | Tesco, Asda, Sainsbury's, Aldi, Iceland, Waitrose, Ocado, Morrisons, Lidl, JioMart, Blinkit, Zepto, Swiggy Instamart. Zepto has **no keyword search** — catalogue walk, categories and product lookups only — so do not offer it for "find me butter"; it needs something to open, not something to search |
| Pharmacy | Apollo, Netmeds, PharmEasy, Tata 1mg, MedPlus, NPPA |
| Jobs | Greenhouse, Workday, Ashby, SmartRecruiters, ZipRecruiter, Foundit, Internshala, Instahyre, LinkedIn |
| Social | Instagram, TikTok, YouTube, X, Reddit, LinkedIn, Facebook, Threads, Bluesky, Pinterest, Tumblr, Twitch, Kick, Snapchat, Telegram, Discord, Truth Social |
| Ads | Meta ad library, TikTok ad library, Google ad transparency |
| Maps and reviews | Google Maps, Trustpilot, Product Hunt |
| Trends and property | Google Trends, Zillow, Redfin |
| Travel, events, web | Agoda, MakeMyTrip, Trip.com, ParkWhiz, SpotHero, website reader and website search |

Country and currency belong to the platform, not to the account: a UK grocer answers in GBP for UK delivery, an Indian quick-commerce platform needs an Indian pincode, an ad library needs a country code. Say the country and currency with any yes.

A handful of platforms are listed but not self-serve: Carrefour KSA, HungerStation, Keeta, Nana, Ninja, Panda, TalabatMart and ToYou. Treat those as "ask us" rather than runnable.

## How to answer a coverage question

One short paragraph: yes or no, which platform answers it, which country and currency, and the price of one representative call. Then one offer to run it. No tool names, no capability ids, no JSON.

When the representative call needs an identifier the person has not given, or its minimum charge is above what they want to spend, say that instead of quoting a number: "eBay prices are per store — give me the seller's name and one page is 5 credits". Ask for the missing identifier rather than inventing one, and never quote a price you have not prepared for a real input.

## Never

- Never claim a platform is covered without finding it in a search result.
- Never invent an input field, a page size, a limit or a price.
- Never run a paid call to test whether something exists: search and describe are free and answer the same question.
