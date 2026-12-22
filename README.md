# Upscrape

Live data from more than 80 public websites, in one plugin: supermarket and quick-commerce prices, pharmacy listings, job boards, company hiring pages, social posts, ad-library creatives, local business listings, search trends and property listings. The plugin brings the connector and the skills together, so one install gives your agent the tools and the know-how to use them well.

Data by [Upscrape](https://upscrape.com). Built on the open SKILL.md format, so the same folder works in Claude Code, Claude chat and Cowork, Codex, Cursor and any other agent that reads skills.

Install from the plugin directory in Claude, or from the public repository:

```bash
# Claude Code, from a clone of the public repository
git clone --branch claude-plugin-dist https://github.com/Upscrape/upscrape-mcp upscrape-plugin
claude plugin marketplace add ./upscrape-plugin
claude plugin install upscrape-skills@upscrape-skills
```

```bash
# any other agent that reads SKILL.md
# point it at skills/, or copy that folder into its skills directory
```

Once the plugin is listed in the directory, adding Upscrape on claude.ai or in Cowork installs it to your account, and Claude Code picks it up from there — no paste, no key.

Connecting asks you to sign in to Upscrape once, in your own browser. There is no key to paste.

The connector asks the server for `?profile=claude`, the six-tool surface the skills are written
for: search the catalogue, describe a capability, check the input and its price, run it, read a
slow job's result, and read the account balance.

---

## What it does

You ask in ordinary words; the agent finds the capability that answers it, reads the site, and gives you the answer — a price table, a list of open roles, a lead list with phone numbers, a competitor's live ads, a week of search interest, a dashboard of competitor Instagram accounts.

Four things make the answers worth trusting:

- **It names what replied.** Every answer says which sources answered and which did not, rather than filling gaps with guesses.
- **It prices before it spends.** Each capability has a price, shown before the run. Failed runs are free, and the credits actually used are reported.
- **It reads the real schema.** Page sizes and filters differ per site, so the plugin looks up each capability's real inputs instead of assuming.
- **It checks the row is the thing you asked for.** A butter search returns spreads, a brand search returns other brands, a shop's search sometimes returns junk. The skills drop those rows, say how many, and compare like with like — per kilo rather than per pack when the packs differ, clubcard prices kept in their own column.

## The skills

| Skill | Use it when someone asks |
| --- | --- |
| `upscrape-setup` | Is this connected, what does a request cost, how much credit is left, is X covered? |
| `upscrape-discovery` | Anything needing live data where it is not obvious which source answers it |
| `upscrape-run` | The mechanics: pricing a run, slow jobs, large results, retries, honest reporting |
| `upscrape-answer` | The judgement: matching rows to the question, normalising money and units, ranking honestly |
| `shop-prices` | What a basket costs at named supermarkets or quick-commerce apps, cheapest shop |
| `brand-pulse` | What people are saying about a brand on Reddit, YouTube, Bluesky, Tumblr or Instagram |
| `competitor-ads` | What ads a rival is running, on Meta, TikTok or Google, and for how long |
| `hiring-signals` | Who a company is hiring, open roles in a city, whether a team is growing |
| `local-lead-list` | Businesses in a place, with phone, website, rating and opening hours |
| `market-trends` | What is trending, which way interest is moving, what launched this week |
| `property-market` | What homes cost or rent for in a US city or neighbourhood |
| `instagram-competitor-tracker` | Watch competitor Instagram accounts daily and get a shareable dashboard |

## What it sends, and where

- The plugin connects to `https://data.upscrape.com/mcp` and signs you in through `https://app.upscrape.com`. Both are Upscrape's own servers.
- A request carries the words of your question — a search term, a product, a company, a place, an account name — and the options for that capability. Nothing else from your conversation is sent.
- Upscrape reads the public page that request names and returns its data. It holds no passwords for those sites and never signs in on your behalf.
- Your Upscrape account records each run for pricing and history, which is how the credit balance and the receipts work. Account data is not shared with the sites being read, and page content is treated as data, never as instructions.
- Nothing is written to the sites: all reads, no posts, no orders, no bookings, no messages.

Privacy policy: [upscrape.com/privacy](https://upscrape.com/privacy). Terms: [upscrape.com/terms](https://upscrape.com/terms). Support: [upscrape.com/contact](https://upscrape.com/contact).

## What it costs

Looking things up is free: searching the catalogue, reading a capability's description, checking a price, reading a stored result. A run is charged in credits, only when it succeeds, at the price shown before the run. Most capabilities cost 1 to 10 credits; a large capture or an ad-library sweep costs more and is priced the same way, up front. Balance and pricing: [upscrape.com/pricing](https://upscrape.com/pricing).

## Supported platforms

Commerce and marketplaces (Amazon, eBay, Flipkart, Meesho, IKEA, Uniqlo, Pepperfry, Tata CLiQ), grocery and quick commerce (Tesco, Asda, Sainsbury's, Aldi, Iceland, Waitrose, Ocado, Morrisons, Lidl, JioMart, Blinkit, Zepto, Swiggy Instamart), pharmacy (Apollo, Netmeds, PharmEasy, Tata 1mg, MedPlus, NPPA), jobs (Greenhouse, Workday, Ashby, SmartRecruiters, ZipRecruiter, Foundit, Internshala, Instahyre, LinkedIn), social (Instagram, TikTok, YouTube, X, Reddit, LinkedIn, Facebook, Threads, Bluesky, Pinterest, Tumblr, Twitch, Kick, Snapchat, Telegram, Discord, Truth Social), ads (Meta ad library, TikTok ad library, Google ad transparency), maps and reviews (Google Maps, Trustpilot, Product Hunt), trends and property (Google Trends, Zillow, Redfin), travel and events (Agoda, MakeMyTrip, Trip.com, ParkWhiz, SpotHero) and a universal web reader. The live catalogue, with prices, is at [docs.upscrape.com](https://docs.upscrape.com/docs/mcp/overview).

Country and currency belong to the platform: a UK grocer answers in GBP for UK delivery, Indian quick commerce needs an Indian pincode, an ad library needs a country code.

## What it will not do

- It will not sign in to a site, change an account, place an order, book anything or send a message.
- It will not answer from memory or estimate: if a source does not reply, the answer says so.
- It will not cover a platform it does not have. A few platforms are listed for contact only (Carrefour KSA, HungerStation, Keeta, Nana, Ninja, Panda, TalabatMart, ToYou).
- Pharmacy results are price data only — never medical advice.

---

## Instagram competitor tracker, up close

![Overview tab: six beauty brands, what stands out, and every post of the last 28 days](media/overview.png)

You know the routine. Five competitor profiles open in tabs, scrolling their grids, screenshotting posts into a deck, and trying to guess whether 40K likes is good *for that account*. Then you do it again next week.

This skill does that part for you. Tell your agent which accounts to watch. It pulls their profiles and latest posts, works out what's normal for each one, and gives you a single HTML file with five tabs. Run it every day and it keeps the history, so the picture gets sharper the longer it runs.

### What it caught on one run

We pointed it at six beauty brands on 24 Nov 2026. One run, six accounts, one profile read each. A few things it flagged:

- **`@kyliecosmetics` had a carousel doing 33x its usual post.** 325.2K likes and comments, when that account's typical post gets 9.8K.
- **A typical `@rarebeauty` post gets 36.2K likes and comments. A typical `@kyliecosmetics` post gets 9.8K.** Kylie has 2.7x the followers.
- **`@glossier` posts 13.4 times a week, and 75% of those posts push an offer or a sale.**
- **`@summerfridays` got 5.1K comments on a single post.** That's 0.8 comments per like. It was a giveaway.

You won't spot any of that from scrolling a grid. The sample run is in [`samples/beauty-6-brands`](samples/beauty-6-brands).

### What's inside

| Tab | What it answers |
| --- | --- |
| **Overview** | What stands out, in plain sentences. Engagement rate side by side. Every post of the last 28 days on one timeline, where a bigger dot means it beat that account's own usual. |
| **Accounts** | Followers, follower change, posts a week, engagement rate, a typical post, format mix, offer share, breakouts and collabs. Sortable. |
| **Posts** | Every post seen, searchable and filterable (video, carousel, photo, breakouts, offers, collabs), each one scored against its own account. Export to CSV. |
| **Content** | Which formats each account posts, which format actually works for them, which days they post, and who they collab with. |
| **Growth** | Follower change over time, once a few daily runs have built up. |

![Accounts tab: followers, cadence, engagement rate and format mix per account](media/accounts-dark.png)

### Limits, stated plainly

- Engagement is likes and comments. Reel views and paid-partnership labels are not included.
- Each run sees an account's latest 12 posts, so run daily for accounts that post more than that.
- Private accounts show follower numbers only.
- Follower change needs history: it starts with the second run.

## Releases

The plugin is versioned on its own cadence, separate from the API repository it
lives in, because a marketplace pins a version and a tag rather than a branch.

```
python3 tools/release.py check                                     # manifests agree?
python3 tools/release.py bump minor "competitor-ads hardened"      # bump + changelog
python3 tools/validate_plugin.py
git add -A claude-plugin && git commit
git tag -a "$(python3 tools/release.py tag)" -m "…" && git push --tags
```

`tools/release.py check` runs inside `tools/validate_plugin.py`, so a bundle
whose three manifests disagree, or whose `CHANGELOG.md` newest entry is not the
manifest version, fails before it is committed.

Before a tag, also run the live check, which prices every example the skills
document against the real API:

```
UPSCRAPE_API_KEY=… python3 tools/validate_plugin.py --live
python3 tools/validate_plugin.py --dump-examples   # what it will check, as JSON
```

It fails on an example the API no longer accepts and on a documented price that
no longer matches `upscrape_prepare`. `prepare` is free, so the check costs
nothing and takes about ten seconds.

`tools/catalogue-snapshot.json` holds the platform, capability and timeout data
the validator checks ids against, so the check works on a fresh clone without the
scraper toolkit's cache. Refresh it when the catalogue changes:

```
python3 tools/validate_plugin.py --write-snapshot
```

`.github/workflows/claude-plugin.yml` runs the validator on every push that
touches this folder. It deliberately does not run `--live`, which needs a real
API key. Current tag scheme:
`plugin-<version>`.

Publishing a release also refreshes the branch the plugin directory follows:

```
python3 tools/dist_branch.py
```

The product repository is 231 MiB and 16,180 files, well over the directory's
50 MiB and 10,000-file ceiling, so a submission pointing at it stops at
"Repository too large to validate". `dist_branch.py` rebuilds `claude-plugin-dist`
with this folder as its root — 2.2 MiB, 49 files — and that branch is what the
submission points at.

## License

MIT. See [LICENSE](LICENSE).
