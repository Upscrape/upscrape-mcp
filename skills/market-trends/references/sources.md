# Market trends: exact calls

Measured live on 10 December 2026. Every Google Trends call is **5 credits flat**
(`per_request`, min = max = 5); every Product Hunt call is **1**. There is no page
pricing on either.

| Call | Capability | Input | Billed | What came back |
| --- | --- | --- | --- | --- |
| Daily trending | `google_trends.trending.daily` | `{"country": "GB"}` | 5 | 0.3s. 10 items, `has_more: false` |
| Ranked trending | `google_trends.trending.list` | `{"country": "GB", "hours": 24, "limit": 20}` | 5 | `hours` takes 4, 24, 48, 168; `limit` up to 500 |
| Related and rising | `google_trends.related.queries` | `{"term": "heat pumps", "geo": "GB", "ranking": "rising"}` | 5 | 14 rows at `data.results`; `limit` capped at 25; **`breakout` was false on all of them**, one at +550% |
| Interest over time | `google_trends.interest.over_time` | `{"terms": ["liquid death", "oatly"], "geo": "GB", "period": "today 12-m"}` | 5 | 2.6s, **53 weekly rows** |
| Interest by region | `google_trends.interest.by_region` | `{"term": "heat pumps", "geo": "GB"}` | 5 | 5.6s. **`term`, singular** — `terms` is rejected. Rows at `results`: `geo_code`, `geo_name`, `has_data`, `value` (England 100, Wales 90, Scotland 76) |
| Leaderboard | `producthunt.leaderboard` | `{"period": "daily"}` | 1 | 1.7s; rows at `data.launches`; `date` is a day |
| Leaderboard, weekly | same | `{"period": "weekly"}` | 1 | `date` is a week id (`"2026-50"`); envelope `url` names it |
| Search | `producthunt.search` | `{"query": "heat pump"}` | 1 | `data.products`, **undated**: `id`, `name`, `slug`, `tagline`, `url`, `logo_url`; `total` and `total_pages` in the envelope |

A four-part briefing is 5 + 5 + 5 + 1 = **16 credits**, as the skill says.

## Daily trending: it tells you its own provenance

The envelope carries a `coverage` block, which is the honest wording to reuse:

```
coverage: {
  item_count: 10,
  observed_at: "2026-12-10T11:21:08…Z",
  order: "source",
  region_basis: "requested_location",
  source: "google_trends_daily_rss",
  source_url: "https://trends.google.com/trending/rss?geo=GB",
  traffic_basis: "approximate_traffic_band"
}
```

Each item has `title`, `approx_traffic` (`"200+"`), **`approx_traffic_min`** (the
number 200), and `news_items[]` with `title`, `source`, `url`, `picture_url`.
`approx_traffic_min` is safe to sort on and unsafe to quote as a volume: the
source itself calls the figure a band. `order: "source"` means what it says —
the list is Google's order, not a ranking you can defend as "the top 10".

## Interest over time: what the 53 rows mean

`{"terms": ["liquid death", "oatly"], "geo": "GB", "period": "today 12-m"}`
returned rows from "Dec 7 – 13, 2025" to "Dec 6 – 12, 2026" — weekly buckets,
`time` as Unix seconds of the bucket start, `formatted_time` for display,
`values` one per term in the order you passed them, and `has_data` one boolean
per term.

- **The last bucket carries `is_partial: true`**; every earlier row has `null`.
  That bucket is the week in progress, so a line that appears to fall at the end
  may simply be half a week, and a direction cannot be called from it.
- `language` came back `en-US` on a `geo: "GB"` request: it is the interface
  language, not the market, and it does not mean the data is US.
- Values are indexed to the peak **within this request**, so 100 is "its best
  week of the last year". Two separate calls never share a scale; put both terms
  in one call, which is why `maxItems` is 2.
- `period` accepts `today 12-m` and `today 5-y` only. Both cost 5, so a
  five-year read is not the expensive option — say which one you ran.
- **No row has a `url`.** Interest and related rows return `url: null`. A link to
  `trends.google.com/trends/explore?date=today 12-m&geo=GB&q=<term>` is built by
  you, not returned by the API.

## Rising means percent, top means index

On `ranking: "rising"`, `value` is a percentage change and `formatted_value`
renders it: `value: 550` came with `formatted_value: "+550%"`. On
`ranking: "top"` the same field is a relative index. Ranking a mixed list by
`value` therefore compares two different scales — pick one ranking per list.

## Product Hunt: which day you are reading

`{"period": "daily"}` on 10 December returned `date: "2026-12-09"` — the
**completed** Product Hunt day, because the site's day closes at midnight Pacific.
So a "today" leaderboard is yesterday's result unless you check `date` and say
which day it is.

For `period: "weekly"` the same field holds a week id (`"2026-50"`) and the
envelope carries `url: …/leaderboard/weekly/2026/50`; rows then span several
`scheduled_at` days (`2026-12-07` to `2026-12-09` in one run), so "this week" is
the week the id names, not the day.

Rows sit at `data.launches` and carry `rank`, `name`, `tagline`, `slug`, `url`,
`scheduled_at` and a nested `product{id, name, slug, url, tagline}`. The `rank` is
Product Hunt's own ordering; quote it and do not re-sort.

## Hiring demand: Foundit trends, measured 14 December 2026

Both calls are **1 credit** and take a two-letter `country` code (`in`, `gb`).

| Call | Input | What came back |
| --- | --- | --- |
| `foundit.skills.trending` | `{"country": "in", "limit": 5}` | `data.skills[]` — a bare list of strings: `["Refer to the Job Description", "Customer Service", "\"Phone Banking\"", "\"Retail Banking\"", "\"Banking Query Resolution\""]`, `result_count: 5`, `has_more: false`. **The source's quoting leaks into the values** (`"\"Phone Banking\""`), and one entry is not a skill at all |
| `foundit.jobs.trending` | `{"country": "in", "limit": 5}` | `data.jobs[]` — role postings with `title`, `company`, `location`, `apply_url`, and the whole `description` as HTML (one row ran to several KB). This is a list of advertisements, **not a ranking**: group the titles yourself |

Why they belong in this skill: search volume says what people look for, a trending-skills list and a page of
trending postings say what employers are hiring and what they name as required skills. It is the only
non-search demand signal in the package, and at 1 credit it is a fifth of a Trends call.

Traps:

- **Strip the source's quotes** before counting a skill, and drop `"Refer to the Job Description"` — it is the
  absence of a skill, not one.
- **A trending posting is not a trend.** One page of five is an anecdote; say how many you read and that the
  ranking is not published.
- `country` is rejected rather than defaulted when it is wrong, unlike Trends' `geo`, which silently goes
  worldwide.
