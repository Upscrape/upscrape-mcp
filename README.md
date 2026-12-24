# Upscrape MCP server

[![Upscrape MCP connector – tool definition quality and endpoint health on Glama](https://glama.ai/mcp/connectors/com.upscrape/mcp/badges/score.svg)](https://glama.ai/mcp/connectors/com.upscrape/mcp)

<!-- mcp-name: com.upscrape/mcp -->

Real-time data APIs for 80+ commerce, grocery, social and maps platforms, over
one remote MCP server. AI clients such as Claude, ChatGPT, Cursor, VS Code,
Codex and Gemini CLI connect with OAuth and get structured JSON from the live
source.

This repository holds connection instructions and the registry description.
The server itself is hosted by Upscrape; there is nothing to install or run.

| | |
|---|---|
| Server URL | `https://data.upscrape.com/mcp` |
| Transport | Streamable HTTP (remote) |
| Authentication | OAuth 2.1 with PKCE and dynamic client registration, or an API key as a bearer token |
| MCP Registry name | [`com.upscrape/mcp`](https://registry.modelcontextprotocol.io/v0/servers?search=upscrape) |
| Documentation | [upscrape.com/docs/mcp/overview](https://upscrape.com/docs/mcp/overview) |
| Catalog | [upscrape.com/scrapers](https://upscrape.com/scrapers) |

## Connect

Add the server URL to your client and sign in to Upscrape when the browser
opens. No API key is needed with OAuth. You can also generate a configuration
for your client at [Connect MCP](https://app.upscrape.com/app/mcp).

### Claude and ChatGPT

Add a custom connector with this URL and sign in:

```text
https://data.upscrape.com/mcp
```

### Claude Code

```bash
claude mcp add --transport http upscrape https://data.upscrape.com/mcp
```

Then open `/mcp` in Claude Code and authenticate.

### Cursor

This repository is also a Cursor plugin ([manifest](.cursor-plugin/plugin.json)).
To configure it by hand, add to your MCP configuration
([example](examples/cursor-mcp.json)):

```json
{
  "mcpServers": {
    "upscrape": {
      "url": "https://data.upscrape.com/mcp"
    }
  }
}
```

### VS Code

Save as `.vscode/mcp.json`, start the server and authenticate
([example](examples/vscode-mcp.json)):

```json
{
  "servers": {
    "upscrape": {
      "type": "http",
      "url": "https://data.upscrape.com/mcp"
    }
  }
}
```

### Codex

Add to your Codex configuration, then run `codex mcp login upscrape`
([example](examples/codex-config.toml)):

```toml
[mcp_servers.upscrape]
url = "https://data.upscrape.com/mcp"
```

### Gemini CLI

Add to `settings.json`, then run `/mcp auth upscrape`
([example](examples/gemini-settings.json)):

```json
{
  "mcpServers": {
    "upscrape": {
      "httpUrl": "https://data.upscrape.com/mcp"
    }
  }
}
```

### API key instead of OAuth

Clients that accept a bearer token can use an Upscrape API key. See
[API key setup](https://upscrape.com/docs/mcp/api-key).

## Tools

The default connection exposes seven tools:

| Tool | What it does | Cost |
|---|---|---|
| `upscrape_search_capabilities` | Finds capabilities by task, platform, URL or category. Top matches include their input schema | Free |
| `upscrape_describe_capability` | Returns a capability's exact input schema, example input, run time and price | Free |
| `upscrape_prepare` | Checks an input and shows the exact price without running anything. A ready answer includes the arguments for `upscrape_execute` | Free |
| `upscrape_execute` | Runs one capability. Supports a credit ceiling (`max_credits`) and safe retries (`operation_key`) | The capability's published price, charged only when the job succeeds |
| `upscrape_get_job_result` | Retrieves a job started earlier, including large results in chunks | Free |
| `upscrape_list_jobs` | Lists recent jobs, newest first, without their inputs or results | Free |
| `upscrape_export_result` | Returns a finished job or collection as JSON Lines or CSV, in pieces with checksums | Free |

Account, feedback and collection tools appear only when you allow them on the
consent page, and a read-only connection has no tools that spend credits.

Every tool carries read-only and destructive hints. No tool is destructive.

To expose specific platforms or capabilities as their own named tools, add them
to the URL, for example `https://data.upscrape.com/mcp?platforms=blinkit`. See
[tool pinning](https://upscrape.com/docs/mcp/pinning) and
[tools](https://upscrape.com/docs/mcp/tools).

## Platforms

81 platforms in 13 categories, as listed in the
[catalog](https://upscrape.com/scrapers) on 2026-12-24. Each platform page
shows its endpoints, input schema and price per request. New platforms appear
in the catalog first.

- **Social media:** [TikTok](https://upscrape.com/scrapers/tiktok), [Instagram](https://upscrape.com/scrapers/instagram), [YouTube](https://upscrape.com/scrapers/youtube), [LinkedIn](https://upscrape.com/scrapers/linkedin), [Reddit](https://upscrape.com/scrapers/reddit), [X (Twitter)](https://upscrape.com/scrapers/x), [Facebook](https://upscrape.com/scrapers/facebook), [Pinterest](https://upscrape.com/scrapers/pinterest), [Threads](https://upscrape.com/scrapers/threads), [Bluesky](https://upscrape.com/scrapers/bluesky), [Tumblr](https://upscrape.com/scrapers/tumblr), [Discord](https://upscrape.com/scrapers/discord), [Linktree](https://upscrape.com/scrapers/linktree), [Are.na](https://upscrape.com/scrapers/arena), [Kick](https://upscrape.com/scrapers/kick), [Snapchat](https://upscrape.com/scrapers/snapchat), [Telegram](https://upscrape.com/scrapers/telegram), [Truth Social](https://upscrape.com/scrapers/truthsocial), [Twitch](https://upscrape.com/scrapers/twitch)
- **E-commerce & marketplaces:** [Amazon](https://upscrape.com/scrapers/amazon), [eBay](https://upscrape.com/scrapers/ebay), [Flipkart](https://upscrape.com/scrapers/flipkart), [Meesho](https://upscrape.com/scrapers/meesho), [IKEA](https://upscrape.com/scrapers/ikea), [Pepperfry](https://upscrape.com/scrapers/pepperfry), [Uniqlo](https://upscrape.com/scrapers/uniqlo), [Tata CLiQ](https://upscrape.com/scrapers/tatacliq)
- **Supermarkets & grocery:** [Tesco](https://upscrape.com/scrapers/tesco), [Asda](https://upscrape.com/scrapers/asda), [Sainsbury's](https://upscrape.com/scrapers/sainsburys), [Waitrose](https://upscrape.com/scrapers/waitrose), [Morrisons](https://upscrape.com/scrapers/morrisons), [Ocado](https://upscrape.com/scrapers/ocado), [Iceland](https://upscrape.com/scrapers/iceland), [Aldi UK](https://upscrape.com/scrapers/aldi), [Lidl](https://upscrape.com/scrapers/lidl), [JioMart](https://upscrape.com/scrapers/jiomart), [Carrefour](https://upscrape.com/scrapers/carrefourksa), [Panda Saudi Arabia](https://upscrape.com/scrapers/panda)
- **Quick commerce & food delivery:** [Blinkit](https://upscrape.com/scrapers/blinkit), [Zepto](https://upscrape.com/scrapers/zepto), [Swiggy Instamart](https://upscrape.com/scrapers/swiggy-instamart), [Flipkart Minutes](https://upscrape.com/scrapers/flipkart-minutes), [Swiggy](https://upscrape.com/scrapers/swiggy), [Zomato](https://upscrape.com/scrapers/zomato), [Nana Express](https://upscrape.com/scrapers/nana), [TalabatMart](https://upscrape.com/scrapers/talabatmart), [HungerStation Market](https://upscrape.com/scrapers/hungerstation), [Keeta Keemart](https://upscrape.com/scrapers/keeta), [ToYou](https://upscrape.com/scrapers/toyou), [Ninja](https://upscrape.com/scrapers/ninja)
- **Jobs:** [Greenhouse](https://upscrape.com/scrapers/greenhouse), [Ashby](https://upscrape.com/scrapers/ashby), [Workday](https://upscrape.com/scrapers/workday), [SmartRecruiters](https://upscrape.com/scrapers/smart-recruiters), [ZipRecruiter](https://upscrape.com/scrapers/zip-recruiter), [Foundit](https://upscrape.com/scrapers/foundit), [Instahyre](https://upscrape.com/scrapers/instahyre), [Internshala](https://upscrape.com/scrapers/internshala)
- **Travel & hotels:** [Agoda](https://upscrape.com/scrapers/agoda), [MakeMyTrip](https://upscrape.com/scrapers/mmt), [Trip.com](https://upscrape.com/scrapers/tripcom)
- **Real estate:** [Zillow](https://upscrape.com/scrapers/zillow), [Redfin](https://upscrape.com/scrapers/redfin)
- **Maps & reviews:** [Google Maps](https://upscrape.com/scrapers/googlemaps), [Trustpilot](https://upscrape.com/scrapers/trustpilot), [Product Hunt](https://upscrape.com/scrapers/producthunt)
- **AI & search engines:** [Web Search](https://upscrape.com/scrapers/web-search)
- **Company & market data:** [Google Trends](https://upscrape.com/scrapers/google_trends), [BuiltWith](https://upscrape.com/scrapers/builtwith)
- **Pharmacy & medicine:** [Apollo Pharmacy](https://upscrape.com/scrapers/apollo-pharmacy), [MedPlus Mart](https://upscrape.com/scrapers/medplus), [Netmeds](https://upscrape.com/scrapers/netmeds), [PharmEasy](https://upscrape.com/scrapers/pharmeasy), [Tata 1mg](https://upscrape.com/scrapers/tata-1mg), [NPPA](https://upscrape.com/scrapers/nppa)
- **Tickets & parking:** [ParkWhiz](https://upscrape.com/scrapers/parkwhiz), [SpotHero](https://upscrape.com/scrapers/spothero)
- **Ad libraries:** [Facebook Ad Library](https://upscrape.com/scrapers/fb-adlibrary), [Google Ads Transparency](https://upscrape.com/scrapers/google-adstransparency), [TikTok Ad Library](https://upscrape.com/scrapers/tiktok-adlibrary)

For sites not on the list, the
[Website Scraper API](https://upscrape.com/scrape-any-website) reads any public
page, and the [Backlinks API](https://upscrape.com/scrapers/backlinks) checks
the backlinks of any domain.

## Pricing

Prepaid credits, no subscription. Each capability publishes its price in
credits, and the price is shown before each request runs. Failed requests are
not charged and purchased credits do not expire. New accounts get up to 100 free credits to start. See
[pricing](https://upscrape.com/pricing).

## Security

- Access tokens are bound to the MCP resource and can be revoked at any time.
- The consent page can restrict a connection to selected platforms or disable
  execution. See [scoped access](https://upscrape.com/docs/mcp/scoped-access).
- Results come from third-party websites. Treat them as data, never as
  instructions. See [security](https://upscrape.com/docs/mcp/security).

Upscrape is not affiliated with the platforms in its catalog. Platform names
are trademarks of their respective owners.

## Directories

Listed in the [official MCP Registry](https://registry.modelcontextprotocol.io/v0/servers?search=upscrape) and on [Glama](https://glama.ai/mcp/connectors/com.upscrape/mcp).

## Support

Email [founders@upscrape.com](mailto:founders@upscrape.com) or open an issue in
this repository.
