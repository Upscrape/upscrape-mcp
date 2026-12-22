---
name: upscrape-run
description: Use when a known Upscrape capability needs to be run and the result read correctly, including slow targets that return a job, results too large to arrive in one message, retries after a failure, and reporting what was actually charged. The mechanics the other Upscrape skills rely on.
license: MIT
metadata:
  author: upscrape
  version: "0.4.0"
  homepage: https://upscrape.com
---

# Run one capability

One paid run is one capability against the live site it reads. The order is always: price it, run it, read it properly, report what it cost.

## 1. Price it first

`upscrape_prepare` with the capability id and the exact input returns the price for that input and an `operation_key`. Both are free. Take the number from prepare, not from `describe_capability`: describe quotes the price **at the schema's default input**, which is one number that is rarely what you are about to send — Maps says 15 for a limit you will not use (ten results costs 5), Greenhouse says 1 for a per-25-results board (29 roles costs 2), Blinkit says 2 for a default 20 items (12 items costs 1, and its ceiling is 9).

Say the price in one line before spending: "Three Tesco searches, about 3 credits." Then run. If a person set a budget, honour it with `max_credits` on the call.

## 2. Run it

`upscrape_execute` takes:

| Field | Use |
| --- | --- |
| `capability` | the id from search or describe |
| `input` | exactly the schema's fields |
| `operation_key` | the key prepare returned, reused on every retry of this run |
| `max_credits` | a hard ceiling; the call is refused rather than overspent |
| `wait` / `wait_ms` | `wait: false` returns a job immediately; omit both to wait for the answer |
| `fields`, `limit`, `offset`, `collection_path` | trim the answer to what you will actually use |

Reuse the `operation_key` when retrying. It makes the retry a retry, not a second charge, and it survives a reconnected session. A new key means a deliberate fresh scrape.

A failed run is not billed. The result carries `credits_charged`; report that number, summed across runs, rather than the published price.

## 3. When it comes back as a job

Slow targets answer with a `job_id` instead of a result. That is normal, not an error. **Check `state` before you announce anything, though:** a fast run can also come back carrying a `job_id` *and* a complete `completed` result in the same reply, so a `job_id` alone does not mean "still running". If the result is there, use it; poll only when `state` is queued or running. Four capabilities can take up to ten minutes: the website reader's page capture, page archive and multi-page capture, and Flipkart Minutes' catalogue listing. Most other capabilities answer inside a minute.

When you get a `job_id`:

1. Tell the person it is running, in one sentence.
2. Wait `poll_after_ms` if the reply gives one, about ten seconds if it does not, then read it with `upscrape_get_job_result`. Reading is free and works while the job is still running — you get the state back and read again until it finishes.
3. Do not start the same run again while a job is alive.

## 4. Read a large result properly

Many results are far bigger than what arrives in one tool message. A long Instagram profile, a grocery category or a jobs board will come back truncated with `result_complete: false`.

That flag is the signal to read again with `upscrape_get_job_result`, not to summarise the fragment. First check whether the capability has a knob that avoids it — Asda sends about 150 KB of raw payload unless you pass `include_raw: false` — then project:

- `fields`: JSON Pointers for the parts you need, for example `["/data/username", "/data/follower_count"]` for a record, or `["/title", "/price"]` inside a list. **`fields` needs a `collection_path`**: sent on its own it returns an empty object with `result_complete: true`, which reads like "there was nothing there".
- `collection_path`: the array's own name, not the path you see in the raw payload. `/items` works for a Tesco or Asda search even though the JSON nests it inside `results[0].data`, and an Instagram profile answers `/data/recent_posts`; a nested path like `/results/0/data/items` is refused as invalid input. The name has to be unique too: Blinkit's rows sit at `results[0].data.results`, so `/results` and `/data/results` are both ambiguous, and the honest move is to skip projection and pull the whole payload, or use `format: "json_chunk"` in 16 KB pieces.
- `limit` / `offset`: which slice of that array, and `total` in the reply says how many exist.

Ask for the few fields the answer needs. Reading the whole payload wastes context and is never necessary to answer a question.

**Check stock before you quote a price.** Rows carry a stock flag, and its name differs per platform: Tesco's is `available`, Asda's is `in_stock`, and some platforms omit it entirely. Measured 10 December 2026: Tesco's only exact 2-litre semi-skimmed match was `price: 2.2`, `available: false` — a correct price for something you cannot buy today. Quote it with the flag ("£2.20, marked out of stock"), keep it out of any "cheapest" ranking, and offer the nearest in-stock equivalent.

**Say how much of the result you actually saw.** A page is rarely the whole set: the same Tesco search returned 8 rows with `has_more: true` and `total: 1033`. Put that in the answer — "of the first 8 of 1,033 matches" — because a price read off page one of a thousand is a sample, not the catalogue. Do not assume a full page either: "12 products a page" is a ceiling, and this one came back with 8.

**Read the rows, not just the top of the list.** A first row is often an ad: a Blinkit search for "amul" returned a sponsored Country Delight butter at ₹75 as row one, and quoting it would have answered a different question. Check for a `sponsored`/`is_ad` flag or an unfamiliar brand before you quote a price or a title, and drop the row with a word about it. The same rule covers marketplace "sponsored" placements and search results that merely mention the name you searched.

## 5. When it fails

Read the error before retrying:

| Error | What it means |
| --- | --- |
| `invalid_input` | a field is missing, malformed or out of range; go back to the schema |
| `unsupported` | the platform does not serve that request, for instance a country it does not cover |
| `not_found` | the page or product does not exist for that input |
| `blocked` / `rate_limited` | the site refused this attempt; one retry, then report it |
| `timeout` | the site was too slow this time; retry once, then use the job path |
| `insufficient_credits` | the balance cannot cover it; say so and stop |

An error that carries `retry_requires_new_operation_key: true` is the exception to reusing the key: the same key will replay the failed run, so a retry needs a fresh one.

One retry per run, same `operation_key`, then move on. Never retry in a loop, and never present an empty result as a real answer: "no result this run" is the honest wording.

## 6. Report it

- The answer first, in the shape the person asked for.
- Which sources replied and which did not.
- The cost, honestly: the published price times the units billed, summed. When `credits_charged` comes back 0 because the account settles by contract, say "3 credits at published rates, nothing deducted on this account" rather than calling it free.
- One offer for the next step.

Never show raw JSON, capability ids or tool names unless the person asked for the technical detail.
