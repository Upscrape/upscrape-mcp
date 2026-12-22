# Changelog

## 0.14.6 — 2026-12-21

Directory submission fixes. No skill changed.

- **`repository` points at a public repository.** It named `Upscrape/upscrape`, which is private
  and answers 404, while both the Claude directory (before a listing goes live) and the Cursor
  marketplace require a public repository. All three manifests now name
  `Upscrape/upscrape-mcp`, branch `claude-plugin-dist`, which `tools/dist_branch.py --remote`
  fills from this folder.
- **Listing links without redirects.** `documentationUrl`, `privacyPolicyUrl` and
  `termsOfServiceUrl` pointed at addresses that answer 301 (`docs.upscrape.com/...`,
  `/privacy`, `/terms`); they now name the final pages (`upscrape.com/docs/mcp/overview`,
  `/legal/privacy`, `/legal/terms`), which the directory page links to.
- **Listing contact.** The author and marketplace owner email is `ashish@upscrape.com`
  (owner, 2026-12-22), the address the store pages show.

## 0.14.5 — 2026-12-15

Skill fixes from the cross-channel audit against the live API (15 Dec 2026), and a `--live`
validator that runs again.

- **Waitrose and Ocado are 2 credits, not 10.** `prepare` quotes 2 for the documented inputs
  (`{"query": "semi skimmed milk", "limit": 12}` and `{"query": "milk"}`); the 10 dated from
  9 December. Fixed in `shop-prices/SKILL.md` and `references/sources.md`.
- **Instahyre's documented input was refused.** `{"query": "backend engineer"}` fails
  `prepare` with `query is not allowed`; the example now uses `{"skills": ["backend"],
  "limit": 5}` and says a free-text `keyword`/`query` is rejected at execute. The
  `instahyre.company.jobs.list` ceiling is 10,000 credits (describe), not 5,000.
- **Morrisons statements reconciled.** `SKILL.md` said it works again (14 Dec) while the
  `Do not use` table and `semantics.md` still called it broken; the list now carries the
  re-test rule instead. **Boots** (no such platform in the 589-capability catalogue) is gone
  from the pharmacy price line.
- **`brand-pulse` X/Twitter row.** The cut table said X was "not in the catalogue";
  `x.tweet.syndication` exists (1 credit, one public tweet by id, no search). Threads and
  Product Hunt were still listed as cut although the 14 Dec table in the same file measured
  them working — the table now says so, and lists the live-but-unmeasured social platforms.
- **`describe`'s top-level number is the default-input quote, not a ceiling.** `hiring-signals`
  and `brand-pulse` now say so, since `max_credits_per_request` is the real cap.
- **House wording and numbering.** "universal web reader and search" became "website reader
  and website search"; `upscrape-setup`'s duplicated step 3 is renumbered 4 and 5; the
  `upscrape-answer` budget example quotes Waitrose/Ocado at 2 credits.
- **`tools/validate_plugin.py --live` runs end to end again.** It had lost `import os`; its
  endpoint used the unaccepted `?profile=claude` (it now warns and falls back to the standard
  endpoint); the edge refuses the Python-urllib user agent with a 403, so it sends its
  own; it read only SSE bodies, so the JSON answer parsed as `{}` and every price failed; a
  duration cell (`3.5s`) was read as 3 credits; `429` replies are retried and calls spaced;
  and the summary called every comparison a match.
- **Measured:** `--live` on 15 Dec against the deployed server checked **54** documented
  examples, **44** price claims, **44** matched, 0 failures. Skills 12, catalogue ids 589.

## 0.14.4 — 2026-12-10

The validator now runs on GitHub, not only when someone remembers.

- **`.github/workflows/claude-plugin.yml`** runs `tools/validate_plugin.py` on every pull request and every push to `main` that touches `claude-plugin/`, with a sparse checkout because nothing outside the folder is read. It does not run `--live`: that needs a real API key, and a key in CI is a separate decision.
- **`tools/catalogue-snapshot.json`** (48 KB, 589 capabilities, 82 platforms) lets the capability-id and timeout checks run on a fresh clone. They previously needed the scraper toolkit's cache and degraded to a warning without it — in CI that would have been a check that silently checked nothing. The validator now prints where its catalogue came from.
- **`--write-snapshot`** refreshes the snapshot from the toolkit cache; run it when the catalogue changes, so an id that disappears upstream fails on the next push instead of going unnoticed.
- Verified both paths: with the cache, 589 capabilities; with `HOME` pointing nowhere (what CI sees), the same 589 from the snapshot, `RESULT: PASS`. A deliberately misspelled capability id exits 1.

## 0.14.3 — 2026-12-10

Documented examples and their prices are now checked against the live API.

Every reference table row is two claims at once — that this input is accepted, and that it costs this much — and neither was visible to the offline validator, which only knows that a capability id exists. That gap is what let `competitor-ads` say Google bills "5 per page" when 5 needs an explicit `limit` and the schema default bills 10.

- `tools/validate_plugin.py --live` prepares every example in the skills' reference tables and **fails on an example the API rejects, or on a documented price that no longer matches the quote**. `prepare` is free; the whole sweep is 36 examples and 33 prices in about ten seconds.
- `--dump-examples` prints exactly what it will check, as JSON, so the extraction can be read without a key.
- Extraction handles the table shapes the skills actually use: numbers in bold, "1 credit; fields …" prose, a trailing parenthetical, and quantity cells like "12 homes in about 21s" or "12 cards in 1.9–10.8s" that are results, not prices. Placeholder rows (`<id>`, `…`) are skipped rather than prepared.

**Verified now, not assumed:** all **36** documented examples prepare `ready: true`, and all **33** documented prices match — Reddit, Bluesky, Tumblr, YouTube, Instagram hashtags, Greenhouse ×4, Ashby, Workday, SmartRecruiters, LinkedIn, Google Maps ×4, Product Hunt ×2, Zillow ×4, Tesco, Asda, Sainsbury's, Aldi, Iceland, Waitrose, Ocado, JioMart, Blinkit, and the four pharmacies plus NPPA. A deliberate wrong price in a table changes the extracted claim, so the check has teeth rather than passing quietly.

## 0.14.2 — 2026-12-10

Full audit against the published Claude-plugin rules and the live API.

**Shipping defects found and fixed**

- A `__pycache__/track.cpython-312.pyc` had reached the published `claude-plugin-dist` branch — the exact kind of file the directory's scan rejects. `dist_branch.py` now purges caches and editor droppings before it builds, and the validator fails on any of them.
- `upscrape-answer`'s description said "rather than a dump" twice in one sentence, and it is the first line a reviewer reads.
- `shop-prices` and `property-market` each carried a `references/sources.md` that their `SKILL.md` never mentioned. Since a model reads `SKILL.md`, the measured tables — including today's Sainsbury's and Tesco corrections — were unreadable.
- `competitor-ads` priced Google at "5 per page" without saying that 5 needs an explicit `limit`: measured, `limit: 5` and `limit: 25` both bill 5, the schema default of 50 bills **10**, so a call that omitted `limit` doubled the page price.
- README installed from the deleted public repository; Codex and Cursor carried `displayName: "Upscrape Skills"` against Claude's `Upscrape`; "Three things" had four bullets.

**New checks in `tools/validate_plugin.py`**

- junk files and symlinks anywhere in the bundle
- a `references/*.md` that `SKILL.md` never names
- a description that repeats a four-word phrase
- `--live`: prepares every documented `| name | id | {json} |` example against the real API and fails on `ready: false`

**Verified clean, not assumed**

- all **36 documented example inputs** across the twelve skills' reference tables prepare as `ready: true` on the live API
- documented prices match `prepare` quotes: Reddit, Bluesky, Tumblr, Product Hunt, Zillow ×4, Workday, SmartRecruiters, Greenhouse (board, jobs, details, departments), Asda, Tesco, Sainsbury's, Aldi, Iceland, Waitrose, Ocado, JioMart, Blinkit, the four pharmacies and NPPA
- every URL in the bundle answers 200; icon is square PNG at 1024/512/256; OAuth discovery (`oauth-protected-resource`, both paths, and the authorization-server document with dynamic registration and PKCE) is correct on `data.upscrape.com`; the catalogue's median capability is 1 credit and 99.2% are 10 or under, so the README's "most cost 1 to 10" holds
- the sample dashboard's claims reproduce from its own CSV (glossier 9 of 12 offers = 75%; kylie's 325,160 on a 33.3x breakout)

## 0.14.1 — 2026-12-10

Submittable layout, and three things the published directory rules caught.

- **The plugin folder passes every rule as it stands**: 2.2 MiB, 50 files, no symlinks, no submodules, no `.DS_Store`, largest file 432 KB, README and LICENSE inside it, every `plugin.json` path inside it.
- **The repository around it does not.** `Upscrape/upscrape` is 231 MiB archived with 16,180 tracked files; the directory stops at 50 MiB and 10,000 files with "Repository too large to validate". New `tools/dist_branch.py` rebuilds a `claude-plugin-dist` branch whose root is this folder and refuses to push if it ever breaks the limit — the submission points at that branch, path `/`.
- **README installed from the deleted public repository.** `/plugin marketplace add Upscrape/skills` and `npx skills add upscrape/skills` are gone; it now describes adding Upscrape from the directory, or a clone of this repository for people with access.
- **One product, one name.** Codex and Cursor said `displayName: "Upscrape Skills"` where Claude says `Upscrape`.
- "Three things make the answers worth trusting" had four bullets under it.

## 0.14.0 — 2026-12-10

Six blind rounds on the four core skills and the two that predated the reference discipline: setup, discovery, run, answer, shop-prices, property-market. Every defect was reproduced against the live data before it was written down.

- **upscrape-setup 0.4.0** — the account carries no `settlement` field (it is on the run result), and usage is `used_requests` inside `usage_period`, in requests rather than credits.
- **upscrape-discovery 0.4.0** — read the output schema, not just the input, or "can you see sold prices" gets a confident no when the answer is yes; a platform hit is not a capability hit (eBay: seven capabilities, no keyword search, listings only inside a named store); what to say when the representative call needs an identifier the person has not given.
- **upscrape-run 0.4.0** — check the stock flag before quoting a price (`available` on Tesco, `in_stock` on Asda: the only exact 2L semi-skimmed match was out of stock); say how much of the result was actually read (8 rows of 1,033, not "12 a page").
- **upscrape-answer 0.4.0** — a volume rate for liquids (per litre, per 100 ml) and which pint was used; round computed rates once, at the end, and print enough to show the gap when a rate declares a winner; the close when the answer needed no call; and the `collection_path` trap stated correctly — a wrong path answers `invalid_input` and still returns a job that completes and bills one unit.
- **shop-prices 0.5.0** — Sainsbury's rows are at `products`, not `items`; Tesco's `clubcard_price` repeats the shelf price and the real Clubcard price is only in `promotions[].description`; Nectar `for_amount` is null on the rows that matter, so read `member_prices[].price.amount`; promotion `start`/`end` decide whether a member price exists yet.
- **property-market 0.4.0** — rentals answer bedroom questions through `unit_types[{beds, rent}]`, never through the community's `min_rent`–`max_rent` (a $953 floor was a one-bed); the description no longer promises a direction of travel the data cannot supply; plan rents beat a community's own stated range where the two disagree.

## 0.13.1 — 2026-12-10

Close the last two unmeasured lines: google_trends.interest.by_region takes term (singular) and returns geo_code rows; Lidl's fields are present but its search ignores the query (SUP-F94CFD98).

## 0.13.0 — 2026-12-10

Confirmation runs on the two corrected edges: brand-pulse gains the summary-probe recipe, the blocked error case and an honest cost line; hiring-signals gains a named comparator and an exception to its opening questions.

## 0.12.0 — 2026-12-10

Both new edges refuted on first contact: Greenhouse's OTE lives in pay_input_ranges[].blurb, not the title (the title says Annual Salary either way), and web.markdown's max_total_bytes is rejected by execute even though prepare approves it.

## 0.11.0 — 2026-12-10

Both unresolved edges closed: brand-pulse gains a budgeted way to test a company claim against a primary document, with measured web.markdown behaviour; hiring-signals gains rules for reading a pay band out of a posting, including the label that says Annual Salary while the sentence says OTE.

## 0.10.0 — 2026-12-10

Third and fourth rounds: review dates and truncation in lead lists, locale-formatted trend values and a two-way growth method, Greenhouse pay fallbacks, Reddit and Instagram read-back paths in brand-pulse, and a coasting signal plus connector-path rerun in the Instagram tracker.

## 0.9.0 — 2026-12-10

Second and third blind rounds on all five skills: hiring-signals regains the filters it wrongly lost, market-trends gains off-term filtering, local-lead-list gains computed distance and thin pages, brand-pulse sorts sponsorship from junk, and the Instagram tracker stops headlining a 13-follower account.

## 0.8.0 — 2026-12-10

Three blind rounds folded: local-lead-list gains review sort and review-row fields plus the placeholder-hours trap, market-trends loses a false breakout rule and gains real growth method and Product Hunt's undated search, and the Instagram tracker's script no longer prices a 1-credit call at 5.

## 0.7.0 — 2026-12-10

local-lead-list and market-trends measured live with new reference files: reviews cost depends on limit, hours[0] is today, upstream_error retries succeed, trends exposes a numeric traffic floor and a provenance block, interest over time is 53 weekly buckets with only the last partial, and the Product Hunt daily leaderboard is the previous day.

## 0.6.0 — 2026-12-10

hiring-signals measured (Greenhouse bills per 25 results; Ashby 2 not 10 and has filters whose query matches descriptions; LinkedIn 5 not 15; salary lives on Ashby's search row and salary_summary merges location tiers) and brand-pulse round 2 (Bluesky read-back path, prepare doubling Instagram's reservation, empty Tumblr rows, foreign-language homographs).

## 0.5.0 — 2026-12-10

brand-pulse measured again: YouTube is 1 credit a page not 5 (14-credit full read), Instagram needs enrich:true for captions and engagement, Instagram's hashtag index does not honour the tag (SUP-8E727708), Tumblr does have noteCount/timestamp/postUrl and matches on tags, read-backs use the raw path (/posts, /data/items, /results), and two-brand comparisons must hold the design identical.

## 0.4.0 — 2026-12-10

competitor-ads rebuilt on live measurement: resolve the advertiser before listing ads (discovery then page), dedupe on collation_id, template tokens in body.text and title, active/all/inactive are separate sets, Meta costs 10 at any limit, Google has no delivery view outside US/DE and returns cuts of unknown total.

The plugin is released on its own cadence even though it lives inside the API
repository: `tools/release.py` keeps the three manifests in step and the tag is
`plugin-<version>`. A marketplace pins the version; the tag says which commit
that version was.

Skills are hardened one at a time by measuring the live API, writing the
semantic rules, then blind-testing the skill on agents who have never seen it
and fixing only what the runs prove.

## 0.3.0 — 2026-12-10

First version under the private-first home. Twelve skills: setup, discovery and
run as the core; `upscrape-answer` carrying the judgement contract the job
skills answer through; and eight jobs — shop prices, competitor ads, brand
pulse, hiring signals, local leads, market trends, property and an Instagram
competitor tracker. Six-tool surface (`profile=claude`), three marketplace
manifests, validator and icons.

`shop-prices` rebuilt on measured semantics: Tesco unit prices and Clubcard
unit prices, Asda `pack_size` and `price_per_uom_value`, Sainsbury's null brand,
Morrisons ignoring its query, Blinkit rows at `/results`, JioMart rows at
`/normalized/products`.
