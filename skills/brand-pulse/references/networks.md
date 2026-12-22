# Brand pulse: exact calls

Every row here comes from a live call on 10 December 2026, brand `Liquid Death`
(or `liquiddeath`, `liquid death`, `liquid death review`), plus a second run for
`gymshark` where the Instagram finding needed a control. Costs are what the
reply's own billing block said, not what `describe_capability` advertises.

| Network | Capability | Input | Billed | What came back |
| --- | --- | --- | --- | --- |
| Reddit | `reddit.posts.search` | `{"q": "liquid death", "limit": 25, "sort": "relevance", "time": "month"}` | 1 | ~9 posts in 5–7s, `has_more: false`. Rows carry `title`, `subreddit`, `score`, `num_comments`, `created_utc`, `permalink`, `id`; **`body` and `url` are null on every row** |
| Bluesky | `bluesky.feed.search_posts` | `{"query": "liquid death", "limit": 10}` | 1 | 1.4s. Rows at `data.posts` with `text`, `author.handle`, `like_count`, `reply_count`, `repost_count`, `quote_count`, `created_at`; `has_more: true` with `next_cursor` |
| Tumblr | `tumblr.posts.search` | `{"query": "liquid death", "limit": 10}` | 1 | 2.6s. Rows carry `blogName`, `postUrl`, `noteCount`, `timestamp`, `tags`, `summary` and `content` blocks whose `media[]` hold image URLs; `result_complete: false` on a normal answer |
| YouTube | `youtube.search.query` | `{"query": "liquid death review", "limit": 10, "type": "video", "sort": "relevance", "max_pages": 1}` | **1 per page** | 0.5s. `video_id`, `channel`, `duration`, `view_count`, `views`, `published` ("3 months ago"), `pages`, `has_more: true` |
| Instagram | `instagram.hashtag-posts.search` | `{"hashtag": "liquiddeath", "limit": 10, "enrich": true, "date_posted": "month"}` | 10 | 12–17s. 10 rows with `post.caption.text`, `like_count`, `comment_count`, `post.taken_at`, `enrichment_status`, `metadata_complete` — **and the rows were unrelated to the hashtag** |

## Costs, as billed rather than as described

| Capability | `describe_capability` | `prepare` / billed |
| --- | --- | --- |
| `reddit.posts.search` | 1 | 1 |
| `bluesky.feed.search_posts` | 1 | 1 |
| `tumblr.posts.search` | 1 | 1 |
| `youtube.search.query` | 5 | **1 a page** (`credits_per_page: 1`), ceiling 25 |
| `instagram.hashtag-posts.search` | 10 | 10 minimum, ceiling 30 |

A full five-network read is 14 credits. The old note in this folder said 18 by
pricing YouTube at 5 — that was `describe`'s default-input quote, not a bill.

## Instagram: what `enrich` buys, and what the index actually does

Without `enrich`, a row is `matched_from`, `media_type`, `shortcode`, `url` —
no caption, no likes, no date. With `enrich: true` the same rows carry
`post.caption.text`, `like_count`, `comment_count`, `post.taken_at`,
`post.code`, `enrichment_status` (`available`) and `metadata_complete: true`.

The index behind it does **not** honour the hashtag. Two runs, same day, same
method:

| Hashtag | Captions that came back | Related to the brand? |
| --- | --- | --- |
| `liquiddeath` | a Frank Miller tribute, Miss Universe's first morning, a Japanese TV appearance, an NYPD staffing post | no |
| `gymshark` | a K-pop fan-con, Formula 1, a pre-workout post | no |

Several rows appeared in both runs with identical `like_count` values (e.g.
16,484), so the two hashtags returned the same index page. `match_mode` said
`web_index` in both, which is the value that is supposed to mean the index
answered. A `keyword_popular` reply is documented as one bounded popular page
that "need not contain" the hashtag — that is the documented fallback, and what
we saw is indistinguishable from it in effect.

Reported as SUP-8E727708 (data quality) with the job id, so this is a product
bug rather than a skill rule. Until it is fixed: enrich, read the captions,
and if they do not mention the brand, say the network is not answering for
that tag instead of returning links and a count.

A `shortcode: "signin"` row with `url: https://www.instagram.com/p/signin/`
appears in unenriched results. It is a login wall, not a post.

## Reddit: what is actually quotable

`body` is null on every row and `url` is null on every row; `permalink` is the
working link (`https://www.reddit.com/r/<sub>/comments/<id>/<slug>/`). `score`
and `num_comments` come with `score_available` and `num_comments_available`
flags — check them before ranking, because a null score is not a zero.

A query asked for 25 posts and returned about nine with `has_more: false`, so
`limit` above nine buys nothing. `permalink` is present on essentially every
row, but one comparison run had a row without it — link what you can and say
where you could not.

## YouTube: the fields that matter

`published` is relative ("3 months ago", "1 year ago"), never a date — do not
convert it into one. `upload_date` (`hour`, `today`, `week`, `month`, `year`)
is the only recency control, and without it a relevance search happily returns
years-old videos. `has_more: true` with `pages: 1` means the next page is
another credit.

## Cut from this skill

| Source | Measurement | Why it is out |
| --- | --- | --- |
| X / Twitter | `x.tweet.syndication` (1 credit) reads one public tweet by id | the catalogue has no tweet search, so X cannot answer a mention question |
| Facebook, Snapchat, Pinterest, Twitch, Kick, Discord, Linktree, Are.na | in the live catalogue (18, 8, 9, 8, 12, 3, 5, 9 capabilities) | not in this skill's measured set — say "not checked" rather than implying they were read |

Threads and Product Hunt were cut on 10 December 2026 and re-measured working on 14 December; they are in the "Five more networks" table below.

## Rules that come from the measurements

- Instagram takes a hashtag, not a phrase: "Nike Air Max" becomes `nikeairmax`.
- Reddit's search field is `q`, not `query`; Bluesky's is `query`. Passing the wrong one fails validation.
- Any call can come back pending when the source is slow. Read it again with `upscrape_get_job_result` before re-running, so the same work is not paid twice.
- Tumblr's `result_complete: false` is normal; it is not a failure.
- Tumblr matches on **tags**, so its hits are the least reliable of the five: one page of ten held Reaper Sans fan art, a gouache painting of seltzer cans and a roleplay blog, all tagged `liquid death`. Read `summary`/`content` before counting, and expect to drop most of the page.
- Bluesky and Tumblr accept no date filter. For a "this month" question, filter on `created_at` / `timestamp` yourself and say you did.
- A truncated answer is read back at the **raw** path: `/posts` for Tumblr, `/data/items` for Reddit, `/results` for Instagram and YouTube. `/data/posts` returns `invalid_input` — the execute envelope nests rows one level deeper than the stored result.

## Truncation is not the same as `result_complete`

`result_complete: false` with a `truncation` block is the tell that the payload was
cut to fit the byte budget, and it happens on ordinary, successful answers: one
Tumblr job came back `result_complete: true` with `truncation.data_original_bytes:
189350` against a 24576 preview budget, so the flag alone does not mean you have
the whole answer. Check both, and read the job back rather than trusting either.

Tumblr `result_complete: false` is normal on a good answer, as documented — but it
is not the only shape. When in doubt, `upscrape_get_job_result` with a
`collection_path` and `fields` is free and always tells you what you actually got.

## Checking a claim (not a network)

`web.markdown` — 1 credit, `url` required. Measured 10 Dec 2026: a plain page returned
in ~25 s; a company investor-relations page failed after two attempts; a large marketing
page returned `response_too_large` until a smaller `max_body_bytes` and `allow_truncated: true`
were set. `max_total_bytes` is listed in the schema and approved by `prepare`, but `execute`
rejects it as `invalid_input` at every value tried; use `max_body_bytes`. Output nests at `results[0].data`, with `capture_backend` (`http` or a browser),
`dom` metadata and the reader-ready text. It is a fetch, not a search: you must already
have the URL, and a URL you invented is not a source.

## Five more networks, measured 14 December 2026

The skill's first cut stopped at Reddit, Bluesky, Tumblr, YouTube and Instagram, which is five of the twenty
social platforms in the catalogue. These five were run that day and belong here because each one answers a
question the first five cannot.

| Network | Capability | Input | Billed | What came back |
| --- | --- | --- | --- | --- |
| Threads | `threads.search` | `{"query": "creatine", "limit": 5}` | **1** | 1 credit, fast. `data.results[]` mixes two row kinds — `{"type": "user", "url": …}` and content rows with `caption`, `like_count`, `reply_count`, `repost_count`, `quote_count`, `media_type`, `taken_at_unix` — so **filter on the row having `content`** before counting mentions. Envelope: `result_count`, `has_more`, `canonical_url` |
| Telegram | `telegram.channel.posts.list` | `{"handle": "durov", "limit": 5}` | **1** | 1 credit. `data.posts[]` with `author`, `channel`, `date` (ISO), `hashtags[]`, `links[]`, `media[]` (photo/video urls). Envelope `next_cursor`, `pages_fetched`, `has_more`. **A public channel handle, not a search**: this reads one channel, so it is a "what did they announce" tool, not a mention feed. `telegram.channel.search_posts` (1) is the keyword path |
| Product Hunt | `producthunt.search` | `{"query": "ai agent", "page": 1}` | **1** | 1 credit. `data.products[]` with `name`, `tagline`, `reviews_count`, `reviews_rating`, `url`, `slug`. The launch-day signal for a tool or app, and the only source here that carries a **rating** with a review count |
| LinkedIn company page | `linkedin.company.posts` | `{"url": "https://www.linkedin.com/company/anthropic/"}` | **10** | 10 credits and it returned `count: 0` with a `coverage.limitations` block explaining that only the bounded **guest** feed is available. **Zero is not "they posted nothing"** — read that block out loud before reporting an empty page, or do not spend the 10 |
| TikTok | `tiktok.user.videos` | `{"handle": "nike"}` | **1** | 1 credit, and a **24 KB** answer: `data.data.itemList[]` is TikTok's own object shape (`author`, `stats`, `video`, `desc`), with `hasMore` and a numeric `cursor`. Read a handful of fields with `collection_path` or read it back in chunks; do not paste it into an answer |

Two more that were tried and are not usable right now:

- `truthsocial.posts.list` (`{"handle": "realDonaldTrump", "limit": 5}`) returned `blocked: The data source is
  temporarily refusing requests` on 14 December 2026. One retry with a new operation key, then say it refused.

Pricing note: every one of these except LinkedIn is **1 credit**, so a six-network sweep (Reddit, Bluesky,
Threads, Telegram, Product Hunt, TikTok) is 6 credits — against 10 for Instagram alone. When someone wants
"social media" and has a small budget, that sweep is the honest answer to give them.
