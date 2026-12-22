---
name: brand-pulse
description: Use when someone asks what people are saying about a brand, product or topic on social media, wants mentions or sentiment from Reddit, YouTube, Bluesky, Tumblr, Instagram, Threads, Telegram, TikTok or Product Hunt, wants recent posts about a launch or a competitor, or wants to compare two brands' buzz.
license: MIT
metadata:
  author: upscrape
  version: "0.8.2"
  homepage: https://upscrape.com
---

# Brand pulse

Find what real people recently posted about a brand, product or topic, and say honestly how much of the picture you actually saw.

Run each call with `upscrape_execute`, giving the capability id and the input listed in the references.

## Before you answer

Read the `upscrape-answer` skill when the request contains a judgement — cheapest, best, the same, compare, worth it — or is misspelled, vague or in a different unit from the data. It carries the matching, normalising and ranking rules this skill's own answer uses.

## Ask before you spend

One question, at most two:

1. "What should I search for, and how far back?" — a brand, product, person or phrase. Default: last 30 days.
2. If the topic is generic ("coffee"), ask whether they mean a brand or the category, because a category returns a flood of unrelated posts. **A brand name can be a foreign-language homograph** — "Bombas" is bombs and pumps in Spanish and Portuguese, and it turned 10 of 10 Bluesky rows and 9 of 10 Tumblr rows into junk. When a page is mostly off-brand in another language, re-run as the brand plus a category noun ("bombas socks") and say that you did.

## What this costs

One extra call exists for checking a claim rather than reading chatter: `web.markdown` on a single page is **1 credit**, and slow — budget it separately and only after the social read.

A full read of the original five networks is **14 credits** — say that before starting and let them drop networks, because Instagram alone is 10 of it.

On this account every billing block reads `credits_charged: 0` with `settlement: "contract"`, so say "N credits at published rates, nothing deducted here" — never "as billed", and never "free".

| Network | Credits, as billed |
| --- | --- |
| Reddit | 1 |
| Bluesky | 1 |
| Tumblr | 1 |
| YouTube | **1 a page** — `describe_capability` says 5 at its default input; `prepare` quotes 1 and one page billed 1. Each extra page is another credit, up to 25 |
| Instagram | **10**, `enrich: true` included; up to 30 with pages |
| Threads | **1** |
| Telegram (one public channel) | **1** |
| Product Hunt | **1** |
| TikTok (one account's videos) | **1**, and a 24 KB payload |
| LinkedIn company posts | **10**, guest feed only — measured returning `count: 0` |

**Define "small" before you spend.** If they gave a budget under about 20 credits, skip Instagram first without being asked — it is 10 of the 14 and it is the one network measured to answer brand tags with unrelated posts. Spending half a ceiling on the network that does not answer, while the question they asked gets one credit, is the mistake to avoid.

So a full five-network read is **14 credits**, not 18: 1+1+1+1+10. **The cheap sweep beats it for breadth:** Reddit + Bluesky + Tumblr + Threads + Telegram + Product Hunt + TikTok is **7 credits** and seven networks, so when the budget is small, offer that instead of Instagram alone. Price the set with `upscrape_prepare` before you promise anything, and never quote a price from `describe_capability` alone. Under a tight budget the drop order is Instagram (10), then LinkedIn (10), then the text networks (1 each), and YouTube last because a page is a credit not five.

## Steps

1. Run the searches in `references/networks.md`. Each takes a plain search term; Instagram takes a hashtag without the `#`. Ten capabilities are documented there and all but two are 1 credit, so **ask which networks they care about rather than defaulting to the expensive one**: the text-and-forum set (Reddit, Bluesky, Tumblr, Threads, Product Hunt) is 5 credits, and Telegram and TikTok are channel and account readers rather than search.
2. **Judge every row before it counts.** A search hit is not a mention: 3 of 25 results in one real run were the search string matching something else (a post about "OAT" artwork, a cycling team, a Tumblr blog whose username was the brand with an extra letter). Read each result, drop the off-brand ones and say how many you dropped.

   Judge against what you can read. On Reddit that is the **title** (there is no body); on Bluesky the post text, and its image alt text where the post text is a fragment; on Tumblr the `summary`, `content` and tags; on YouTube the video title and channel; on Instagram the caption, and only with `enrich: true`. Where you have nothing but a URL, you cannot judge it — say so instead of counting it, and say how many you could not judge.
3. Read sentiment yourself, and label it as your read, not a measured score. Nothing in the results is a sentiment field.
4. Say which networks had nothing. No posts on Tumblr is not silence in the world.

## Reading the answer

- Reddit gives `title`, `subreddit`, `score`, `num_comments`, `created_utc`, `permalink`. **`body` and `url` are null on every row** — the title is the only text you can quote and `permalink` is the link. `score_available` and `num_comments_available` say whether the count is real, so check them before ranking. Engagement there means comments, not upvotes alone. One query returned about nine posts whatever the `limit`.
- YouTube gives `title`, `channel`, `channel_id`, `video_id`, `duration`, `view_count` and `published` — a **relative** string like "6 years ago", not a date — plus `views` ("31,224 views"). Build the link from `video_id` (`https://youtu.be/<video_id>`); the row has no URL field. Set `upload_date` (`hour`, `today`, `week`, `month`, `year`) when they asked for "now": without it a relevance search returns years-old videos. A video is not a mention, so say "videos about" rather than "people saying".
- Bluesky returns `data.posts` (not `results`), with `like_count`, `reply_count`, `repost_count`, `quote_count`, `created_at` and `author.handle`; counts are small, so do not scale them up to a trend. `has_more` and `next_cursor` say the index has more. There is no web link in the row — it carries an `at://` `uri`, so build `https://bsky.app/profile/<handle>/post/<rkey>` from the handle and the last segment of the uri, or say where it is rather than linking.
- Tumblr gives `blogName`, `postUrl`, `noteCount`, `timestamp`, `tags`, `summary` and `content` (blocks whose `media[]` carry image URLs). So it does have a link, a note count and a date — an earlier version of this file said it had none, which was wrong. `result_complete: false` comes back on a normal answer; do not read it as a failure.
- **Tumblr rows can arrive entirely empty** — every field null — inside a normal `result_complete: false` answer. Drop them and count them as unjudgeable rather than as mentions.
- **On Tumblr the tag is what matched, and a tag is not a mention.** One real page held Reaper Sans fan art, a gouache painting of seltzer cans and a roleplay blog, all tagged `liquid death`. Read `summary` or the `content` text and drop the ones that are not about the brand.
- **`prepare` inflates Instagram unless you stop it.** It injects `max_pages: 2` and `page: 1`, which doubles the reservation to 20 credits; pass `max_pages: 1` and `max_credit_millis: 10000` yourself. And a run can fail outright (`state: "failed"`, no billing block at all) — that is the source, not your input; say so and do not retry at 10 credits without asking.
- **Instagram's payload has no `total_count`.** It returns `has_more`, `hashtag`, `match_mode`, `next_page`, `pages` and `results`. Trust `has_more` and `next_page` over `pages`: one answer carried `pages: 1` next to `has_more: true, next_page: 2`. Expect fewer rows than you asked for — an 8-row answer where 10 were requested is normal.
- **Big payloads need `format: "json_chunk"`.** `collection_path` plus `fields` is capped at the same ~24 KB preview budget as the original answer, so an 86 KB Tumblr job or a 220 KB Instagram job comes back with one row while the envelope claims `returned: 7`. When a read-back looks short, walk `json_chunk` with `byte_offset` and `next_byte_offset` instead.
- **A cycling team is not automatically junk.** EF Education-Oatly is a real sponsor, and five of 25 Bluesky rows were genuine brand exposure. Sort matches into three buckets, not two: about the product, **brand present but not the product** (sponsorship, kit, team news), and off-brand. Only the third is junk; say what the second contributed before you set it aside.
- **The homograph trap is not only foreign-language.** On YouTube the highest-viewed "Oatly" result was a Fortnite stream on a channel called **Oatley** — 25,322 views, nothing to do with oats. Read the channel name and the description, not just the title.
- **Instagram is only worth 10 credits with `enrich: true`.** Without it a row is `matched_from`, `media_type`, `shortcode`, `url` and nothing else: no caption, no likes, no date, so nothing to judge and nothing to quote. With it each row carries `post.caption.text`, `like_count`, `comment_count`, `post.taken_at`, `enrichment_status` and `metadata_complete`. Always pass `enrich: true`, `date_posted` (`any`, `day`, `week`, `month`, `year`) when they asked for "recent", and `media_type: "posts"` or `"reels"` when they named one.
- **Instagram's index does not reliably honour the hashtag.** Measured on 10 Dec 2026: `hashtag: "liquiddeath"` returned a tribute to Frank Miller, a Miss Universe post and a Japanese TV appearance; `hashtag: "gymshark"` returned K-pop and Formula 1 posts, with several rows appearing in **both** runs at identical like counts. Captions mentioned neither brand — and a later run the same day returned a third, different set of unrelated posts, so the point is the behaviour, not those particular rows. Read the captions and, when most rows are unrelated, report that the source is not answering for that tag rather than handing over ten links and a count. `match_mode` says `web_index` when the index answered and `keyword_popular` when it fell back, and the fallback page need not contain the hashtag at all.
- Drop the login-wall row: `shortcode: "signin"` with `url: https://www.instagram.com/p/signin/` appears in results and is not a post.
- `limit` is a target, not a cap: a whole index page is returned, so a reply can carry more rows than asked. Read `has_more`, `pages` and `next_page` rather than assuming you got exactly `limit`, and do not look for a `total_count` — it is not in any of these payloads.

## When a source fails

- A call that answers with a pending `job_id` is not a failure: wait the `poll_after_ms` it gives (about ten seconds if none), then read `upscrape_get_job_result`. Never restart a run that is still going. Reddit routinely takes 25–30s and retries internally, so a slow first answer is the source working, not a failure.
- **A long answer is truncated, and the read-back path is the raw shape, not the envelope you saw.** Tumblr's answer arrived at 63–65 KB against a 24 KB budget; read it back with `collection_path: "/posts"`, not `/data/posts`, which returns `invalid_input`. The rows sit at `results[0].data.posts` in the execute envelope but at `/posts` in the stored result. Same for Reddit and Bluesky and Tumblr (`/items` for Reddit, `/posts` for the other two), and Instagram and YouTube (`/results`). Reddit's stored root is `{has_more, items}`, so `/data/items` is refused with `invalid_input`.
- Reddit returns at most about nine posts a query whatever `limit` says, and can return fewer with `has_more: false` and no reason — one Oatly query returned 7 whose newest was twelve days old. A short list is a result, not a failure, and a genuinely quiet fortnight looks exactly like a capped page until you read the dates.
- One retry, then move on and name the network that failed.
- **Threads works now, on a one-word query.** It failed every two-word query on 9 Dec and took 40–168 seconds when it answered; on 14 Dec 2026 `{"query": "creatine", "limit": 5}` returned in seconds for 1 credit. Filter its `results[]` on rows that carry `content`, because user rows (`{"type": "user", "url": …}`) are not posts.
- **Telegram and TikTok are not mention searches.** `telegram.channel.posts.list` reads one public channel's posts and `tiktok.user.videos` reads one account, so they answer "what did they post" and not "who is talking". Use `telegram.channel.search_posts` for keywords.
- **LinkedIn's `count: 0` is not silence.** `linkedin.company.posts` returned `count: 0` for a large company on 14 Dec 2026 with a `coverage.limitations` block saying only the bounded guest feed is available. It costs 10 credits; read that block before reporting an empty page.
- **Truth Social refused** on 14 Dec 2026 (`blocked: The data source is temporarily refusing requests`). One retry with a new operation key, then name it as dark.
- Name the network that failed in the answer. Do not let a ten-network sweep imply the web.
- If two or more fail, say the networks are not answering right now rather than presenting a partial picture as the whole.

## Checking a company claim

These networks are evidence of what people say, not of what happened. When the chatter is about a crash, a buyout, a recall or a lawsuit, separate the two — and test the claim with one cheap call.

- `web.markdown` fetches one public page as clean text for **1 credit**. Give it a `url` you were actually given: the link inside a post, the company's own newsroom page, a regulator's notice. **Never build an investor-relations URL from a pattern and call it a source.**
- It is slow and unreliable on heavy sites. Measured: `https://example.com` returned in about 25 s; a company investor-relations page **failed outright** after two attempts; an 800 KB marketing page kept retrying past 45 s. Expect the job path (`poll_after_ms`, then `upscrape_get_job_result`), and do not hold a brand answer open waiting for it.
- **`max_total_bytes` does not work.** It is in the schema and `prepare` says `ready: true`, but `execute` rejects it with `invalid_input` at every value tried (20 KB, 64 KB, 200 KB, 1 MB, 3 MB). Use **`max_body_bytes`** plus `allow_truncated: true` when a page is too big; that pair is accepted, and dropping `max_body_bytes` is what fixes `response_too_large`.
- **Probe first with `detail: "summary"`.** It returns a compact record in about six seconds — on a BBC News front page, `estimated_result_bytes` 10,775 against a 512 KB page, rendered in a browser (`capture_backend: "host_browser_acquisition"`, `browser_attempts: 1`). Then decide whether to pay for the text.
- **A 200 with no content is not evidence.** One `standard` fetch returned `status_code: 200`, `outcome.overall.status: "complete"`, `capture_backend: "http"`, `dom.rendered: false`, 936 characters of footer and nav and nothing about the brand. Read `stats.text_chars`, `stats.source_blocked`, `stats.browser_attempts` and `stats.capture_backend` — those four tell you whether the page had content, and they survive truncation because `stats` is small. A `text_chars` in the low hundreds on a page that should be long means you fetched a shell.
- `detail: "summary"` keeps the readable text at **`parsed.text`** and only an excerpt of it; the full reader-ready text needs `detail: "standard"`, which is the mode that returns megabytes. So the sequence is: summary to see whether the page mentions the claim at all, then one standard read of that page if it does.
- **`fields` is ignored in `json_chunk`.** The projection only applies to a preview; chunked reads return the raw record, so a 242 KB job is 15 chunks whatever you ask for.
- Report three lines, not one: **the claim** ("a 97% crash and a $4.13 bid"), **who is making it** (two Reddit threads by the same author, no filing), and **what the document says** — or "no primary document was reachable". An unreachable document means unverified, not false.
- **The usual case is that no link exists.** Reddit rows carry `url: null` and `body: null`, and the other four networks return only their own post URLs, so a social read almost never hands you a document. Ask for the link and spend nothing until it arrives: this is the normal shape of the question, not a failure.
- **`blocked` is its own failure.** Reddit died after three attempts with `code: "blocked"`, `retryable: false` and `next_action: "Do not repeatedly start new jobs"` — and a single retry with a new key then worked. So: on `blocked`, wait, retry **once**, and if it blocks again report the network rather than hammering it.
- If nothing in the material links to a primary document, say so and ask for the link. Repeating a share-price story as fact oversteps; calling it false without looking oversteps the same way.

## Two brands side by side

Comparing brands means the same design twice, not the best available for each. Hold the query (the bare brand name, or the same extra word for both), the limits, the window and the page cap identical, and drop a network for **both** or neither — Instagram at 10 credits each is 20 for a pair, so either spend it twice or say it is out. Price every call with `prepare` before starting, and keep each network's numbers inside that network.

Then separate product talk from company talk before calling a winner. One real comparison was decided entirely by that step: a drinks brand's Reddit volume was 88% stock threads about a takeover at $4.13 a share, while the rival's was all about the drink. Counting rows would have picked the wrong brand.

## How to answer

Three parts:

1. One sentence of substance: what the conversation is actually about, in their words, with the strongest example linked.
2. A table: network, posts found, top post, engagement number, link.
3. The receipts footer: **Checked** (networks that answered), **Couldn't get** (networks that failed, and that this is not the whole web), **Cost**, **Next** (one offer: watch this weekly, or compare a rival next).

## Never

- Never present "no results" as "nobody is talking about you". Say the search found nothing on those networks in that window.
- Never merge counts across networks into one "mentions" figure, and never describe these ten sources as "social media" in general: X, Facebook pages, Snapchat, Pinterest, Twitch and Kick are in the catalogue and not in this skill's measured set.
- Never state a sentiment percentage you did not compute from quoted posts, and never compute one from fewer than ten posts.
- Never present a company-level claim as verified when the only evidence is posts, and never invent the URL that would verify it.
