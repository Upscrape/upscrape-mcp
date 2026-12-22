---
name: upscrape-setup
description: Use when someone asks whether Upscrape is connected and working, what a data request will cost, how much credit is left, which platforms and countries are covered, or asks for a first try. Also the right skill when any other Upscrape request cannot run because of a connection, permission or balance problem.
license: MIT
metadata:
  author: upscrape
  version: "0.4.0"
  homepage: https://upscrape.com
---

# Upscrape setup and health check

Answer three things, in this order: does it work, what does it cost, what can it read.

## Steps

1. Call `upscrape_get_account` and read the billing mode, the balance and the usage it returns.
2. Read the mode before the number, because a balance of `null` is normal and is not zero. On a **contract** account (`billing_mode: "contract"`) `credit_balance` and `available_credits` are null and there is no reservation ceiling, so say "this account settles by contract, so runs show a published price and are not deducted from a balance". Only stop the work when the account is not entitled or a paid run refuses on credit.

   **The account does not carry a `settlement` field** — measured 10 December 2026, its keys are `status`, `billing_mode`, `credit_balance`, `available_credits`, `included_requests`, `max_concurrent_jobs`, `used_requests`, `usage_period`, `reserved_credits_ceiling`, `available_features`, `assistant`, `observed_at`, `message`. `settlement` appears on a **run result**, not here, so do not wait for it before answering: `billing_mode` alone is the signal, and the run's own `credits_charged: 0` with `settlement: "contract"` is what confirms it later.
3. Usage is in **requests, not credits**: `used_requests` (5,180 on this account) counts inside `usage_period` (`starts_at` / `ends_at`), and `assistant` carries a sub-quota of its own. There is no per-period credit total on the account, so "how much have I used" can be answered as requests and as runs you priced, never as a credit figure you inferred.
4. If the person asked what a request costs, call `upscrape_prepare` for the capability and their actual input and quote its price. `upscrape_describe_capability` is free but quotes the price **at the schema's default input**, which is usually not what they will run: Blinkit's describe says 2 while a 12-result search costs 1 and the ceiling is 9. Never quote a price from memory or from this file.
5. Offer one small, cheap proof: one search, chosen by you and named in the offer, with its price. When they have named no topic, pick one from the catalogue that fits what little you know and offer it by name — never ask them to invent a subject.

## How billing actually works

- Looking things up is free: searching the catalogue, reading a capability's description, validating inputs.
- A paid run charges only when it succeeds. A run that fails is not billed.
- The result of a paid run carries `credits_charged` and a `settlement` field. On a contract account `credits_charged` is **0** for a run that was billed one unit, so quoting it alone would tell the person their request was free. Report both: "1 unit, 1 credit at published rates, nothing deducted on this account".
- Never invent a total. If three runs happened, add their priced units and say so.
- If a person's balance is low, suggest fewer platforms or fewer items rather than a smaller page.

## What the catalogue covers

Read `upscrape_search_capabilities` with no query, or with a `category`, to answer "do you have X". There are exactly six categories — `commerce`, `social`, `web`, `events`, `ads`, `records` — and asking for anything else (grocery, jobs, maps) returns nothing, because those are families inside `commerce` and `social`, not categories. Use `platform` for a site, or a plain `query` (Blinkit, Zillow, Google Trends). Countries are per platform, not global: a UK grocer reads UK prices, an Indian quick-commerce platform needs an Indian pincode, and an ad library needs a country code.

When the person names a company or a shop, search the catalogue for it before answering whether it is covered. State the platform's country and currency along with the yes.

## How to answer

- Plain language. No tool names, no capability ids, no JSON.
- Three short parts: whether it is ready, what a typical request costs, one concrete thing it could do for them now.
- If something is missing (no balance, no permission, a platform not covered), say which one, in one sentence, and what fixes it.

## Never

- Never claim a capability exists without finding it in the catalogue.
- Never run a paid call to check connectivity when `get_account` already answers it.
- Never promise a currency, country or delivery radius the platform does not serve.
