#!/usr/bin/env python3
"""Validate the Upscrape Claude plugin package before it is committed.

Checks the Claude manifest and the MCP config, every skill's frontmatter against
the Agent Skills spec, that every tool named in a skill is on the connection's
six-tool surface, that every capability id named in a skill exists in a
catalogue snapshot, and that references resolve.

Usage: python3 tools/validate_plugin.py [path/to/platforms.json]
Exit code 0 means the package is structurally sound.
"""
import json, os, re, sys, pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
# A full catalogue dump when the toolkit cache is present, otherwise the small
# snapshot committed beside this script so CI can check capability ids too. The
# snapshot carries only what the checks read: platform ids, capability ids and
# timeouts.
SNAPSHOT = pathlib.Path(__file__).resolve().parent / "catalogue-snapshot.json"
_explicit = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else None
_cache = pathlib.Path.home() / ".cache/tplv2/platforms.json"
CATALOGUE = _explicit or (_cache if _cache.exists() else SNAPSHOT)

# The surface `?profile=claude` lists; see UpscrapeWeb.MCP.ClaudeSurface.
SURFACE = {
    "upscrape_search_capabilities",
    "upscrape_describe_capability",
    "upscrape_prepare",
    "upscrape_execute",
    "upscrape_get_job_result",
    "upscrape_get_account",
}

ALLOWED_FRONTMATTER = {
    "name",
    "description",
    "license",
    "compatibility",
    "metadata",
    "allowed-tools",
}

# Two segments are enough: blinkit.search, threads.search and producthunt.search are
# capability ids, and the earlier three-segment pattern could never see them. Underscores
# appear in platform ids (google_trends), and the lookahead stops a match at a prefix
# (telegram.channel out of telegram.channel.posts.list).
CAP_PAT = re.compile(
    r"\b([a-z0-9][a-z0-9_-]*\.[a-z][a-z0-9_-]*(?:\.[a-z][a-z0-9_-]*)*)(?![.\w-])"
)
NOT_AN_ID = re.compile(r"\.(com|co|in|io|org|net|uk|de|ca|nl|be|us|ai|app|dev|json|ya?ml|md|py|txt|png|svg|jpg)$")
ID_IGNORE = {
    "boards.greenhouse.io",
    "job-boards.greenhouse.io",
    "body.text",
    "data.upscrape.com",
    "app.upscrape.com",
    "docs.upscrape.com",
    "upscrape.com",
    "github.com",
    "nvidia.wd5.myworkdayjobs.com",
    "www.instagram.com",
}

errors, warnings = [], []


# A description like `Use when: someone asks` is not YAML: the colon after a bare scalar
# opens a mapping. Two Hermes skills shipped that way and only a real parser caught it, so
# this parses the block when PyYAML is present and otherwise looks for the same shape.
YAML_KEY = re.compile(r"^([A-Za-z0-9_-]+):\s+(.*)$")


def parse_frontmatter(name, block):
    try:
        import yaml
    except ImportError:
        yaml = None
    if yaml is not None:
        try:
            parsed = yaml.safe_load(block) or {}
        except Exception as exc:
            fail(f"{name}: frontmatter is not valid YAML: {str(exc).splitlines()[0]}")
            return
        if not isinstance(parsed, dict):
            fail(f"{name}: frontmatter is not a mapping")
        return
    for line in block.splitlines():
        m = YAML_KEY.match(line)
        if not m:
            continue
        value = m.group(2).strip()
        if value and value[0] not in {'"', "'"} and ": " in value:
            fail(
                f"{name}: frontmatter {m.group(1)} value contains ': ' unquoted, "
                "so YAML cannot parse it"
            )


# --- reference-table parsing -------------------------------------------------
# A row in a skill's reference table is two claims at once: that this input is
# accepted, and that it costs this much. Both are checked live by --live.
CAP_CELL = re.compile(r"^([a-z0-9][a-z0-9.-]+\.[a-z0-9_.-]+)$")
# A price cell is a bare number, optionally followed by the word credit or the
# unit it is charged per, optionally followed by a parenthetical. The guard
# wordlist keeps "12 homes in about 21s" and "12 cards in 1.9-10.8s" from being
# read as prices.
PRICE_CELL = re.compile(r"^(\d+)(?!\.\d)\s*(?:credits?|per page|a page|a call)?\s*(?:$|[(:;,.\u2014\u2013-])", re.I)
PRICE_INLINE = re.compile(r"(\d+)\s*credits?\b", re.I)
QUANTITY_WORD = re.compile(
    r"\b(seconds?|ms|rows?|results?|cards?|communities|homes|items?|posts?|ads?|creatives?|roles?|listings?)\b",
    re.I,
)
# A cell that starts with a duration is a measurement, never a price: "3.5s", "0.7s", "1.9-10.8s".
DURATION_CELL = re.compile(r"^\d+(?:\.\d+)?\s*(?:s|ms|sec|secs|seconds?|min|minutes?)\b", re.I)


def cell_value(cell: str) -> str:
    return cell.strip().strip("`").replace("**", "").replace("__", "").strip()


def table_claims(text):
    """(capability, input, claimed credits or None) for every example row."""
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell_value(c) for c in line.strip().strip("|").split("|")]
        if len(cells) < 3:
            continue
        cap = next((c for c in cells if CAP_CELL.match(c)), None)
        json_at = next((i for i, c in enumerate(cells) if c.startswith("{")), None)
        if not cap or json_at is None:
            continue
        try:
            given = json.loads(cells[json_at])
        except ValueError:
            continue
        # `<id>` and an ellipsis are placeholders, not an example anyone can run.
        if any(isinstance(v, str) and (v.startswith("<") or "\u2026" in v) for v in given.values()):
            continue
        claimed = None
        for cell in cells[json_at + 1 :]:
            head = cell.split(";")[0].split(",")[0]
            if QUANTITY_WORD.search(head) or DURATION_CELL.match(cell):
                continue
            match = PRICE_CELL.match(cell) or PRICE_INLINE.search(cell)
            if match:
                claimed = int(match.group(1))
                break
        yield cap, given, claimed


if "--write-snapshot" in sys.argv:
    cache = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 and not sys.argv[1].startswith("-") else _cache
    if not cache.exists():
        sys.exit(f"no catalogue at {cache}; pass the path to a platforms.json")
    slim = {
        "generated_at": __import__("datetime").datetime.now(__import__("datetime").timezone.utc)
        .replace(microsecond=0)
        .isoformat(),
        "source": "live catalogue (upscrape_search_capabilities), trimmed to id and timeout_ms",
        "platforms": [
            {
                "id": platform["id"],
                "capabilities": [
                    {"id": cap["id"], "timeout_ms": cap.get("timeout_ms")}
                    for cap in platform.get("capabilities", [])
                ],
            }
            for platform in json.loads(cache.read_text()).get("platforms", [])
        ],
    }
    SNAPSHOT.write_text(json.dumps(slim, indent=1) + "\n")
    print(f"wrote {SNAPSHOT.relative_to(ROOT)}: {sum(len(p['capabilities']) for p in slim['platforms'])} capabilities, {len(slim['platforms'])} platforms")
    sys.exit(0)

if "--dump-examples" in sys.argv:
    for _path in sorted((ROOT / "skills").rglob("*.md")):
        if _path.name == "SKILL.md":
            continue
        for _cap, _given, _claimed in table_claims(_path.read_text()):
            print(json.dumps({"capability": _cap, "input": _given, "claimed": _claimed}))
    sys.exit(0)

def fail(msg):
    errors.append(msg)


def warn(msg):
    warnings.append(msg)


# 0. nothing in the bundle that a directory review or a security scan rejects:
# caches, editor droppings, symlinks. A __pycache__ file reached the published
# distribution branch once before this check existed.
JUNK = {"__pycache__", ".DS_Store", "Thumbs.db", "desktop.ini", ".pytest_cache", ".mypy_cache"}
for path in ROOT.rglob("*"):
    if path.name in JUNK:
        fail(f"junk in the bundle: {path.relative_to(ROOT)} (remove it; it ships to users)")
    elif path.suffix in {".pyc", ".pyo", ".tmp", ".swp"}:
        fail(f"junk in the bundle: {path.relative_to(ROOT)} (remove it; it ships to users)")
    elif path.is_symlink():
        fail(f"symlink in the bundle: {path.relative_to(ROOT)}; the directory blocks them")

# The live key shape is `"upk_live_" <> base64url(32 bytes)` in the product repository, so the
# suffix carries `-` and `_`; a pattern of [A-Za-z0-9] alone cannot match a real key. Same list
# as the Hermes and ChatGPT validators.
SECRET_PATTERNS = [
    re.compile(r"upk_live_[A-Za-z0-9_-]{16,}"),
    re.compile(r"upat_[A-Za-z0-9_-]{16,}"),
    re.compile(r"uprt_[A-Za-z0-9_-]{16,}"),
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),
    re.compile(r"ghp_[A-Za-z0-9]{20,}"),
    re.compile(r"AKIA[0-9A-Z]{16}"),
]
for path in ROOT.rglob("*"):
    if not path.is_file() or "__pycache__" in path.parts:
        continue
    if path.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp", ".gif", ".ico", ".ttf", ".otf"}:
        continue
    text = path.read_text(errors="ignore")
    for pattern in SECRET_PATTERNS:
        if pattern.search(text):
            fail(f"credential-looking string in {path.relative_to(ROOT)} (a live key never ships)")

# 1. manifests ---------------------------------------------------------------
plugin_path = ROOT / ".claude-plugin" / "plugin.json"
mcp_path = ROOT / ".mcp.json"
plugin, mcp = {}, {}

if not plugin_path.exists():
    fail(".claude-plugin/plugin.json missing")
else:
    try:
        plugin = json.loads(plugin_path.read_text())
    except Exception as exc:
        fail(f"plugin.json is not valid JSON: {exc}")

if not mcp_path.exists():
    fail(".mcp.json missing")
else:
    try:
        mcp = json.loads(mcp_path.read_text())
    except Exception as exc:
        fail(f".mcp.json is not valid JSON: {exc}")

for field in ("name", "version", "description", "author", "license"):
    if not plugin.get(field):
        fail(f"plugin.json missing {field}")

name = plugin.get("name", "")
if name and not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", name):
    fail(f"plugin.json name {name!r} must be kebab-case")
if name and re.search(r"\b(claude|anthropic|anthropics)\b", name):
    fail(f"plugin.json name {name!r} reads as one of Anthropic's own plugins")
version = str(plugin.get("version", ""))
if version.count(".") != 2:
    fail("plugin.json version must be semver like 0.3.0")
if len(plugin.get("description", "")) > 4000:
    fail("plugin.json description is longer than 4000 characters")
if len(plugin.get("description", "").split()) < 40:
    warn("plugin.json description is shorter than 40 words; directory listings expect a full one")

for key in ("homepage", "documentationUrl", "supportUrl", "privacyPolicyUrl", "termsOfServiceUrl"):
    value = plugin.get(key)
    if value is None:
        continue
    if not str(value).startswith("https://"):
        fail(f"plugin.json {key} must be an https URL")

icon = plugin.get("icon")
if not icon:
    warn("plugin.json sets no icon; the directory listing falls back to a blank tile")
elif not (ROOT / icon.lstrip("./")).exists():
    fail(f"plugin.json icon points at a missing file: {icon}")
else:
    try:
        from PIL import Image

        with Image.open(ROOT / icon.lstrip("./")) as im:
            w, h = im.size
        if w != h:
            fail(f"plugin.json icon is {w}x{h}; directory icons are square")
        if w < 256:
            warn(f"plugin.json icon is {w}px; 512px reads best in the directory")
    except ImportError:
        warn("Pillow is not installed, so the icon's shape was not checked")

hosts = (plugin.get("network") or {}).get("hosts")
if not hosts:
    warn("plugin.json network.hosts is missing")
else:
    for host in hosts:
        if not isinstance(host, str) or "/" in host:
            fail(f"plugin.json network.hosts entry {host!r} should be a bare host name")

servers = mcp.get("mcpServers", {})
if len(servers) != 1:
    fail(f".mcp.json declares {len(servers)} servers; a plugin carries one")
for sname, server in servers.items():
    url = str(server.get("url", ""))
    if not url.startswith("https://"):
        fail(f".mcp.json server {sname} needs an https url")
    if server.get("type") not in ("http", "streamable-http"):
        fail(f".mcp.json server {sname} must be type http")
    if "profile=claude" not in url:
        fail(f".mcp.json server {sname} must carry profile=claude so the surface is the six tools")
    if url.split("?")[0] != "https://data.upscrape.com/mcp":
        fail(f".mcp.json server {sname} points at an unexpected endpoint: {url}")
    # The profile has to be one the server accepts. `Profiles.valid?/1` in this
    # same checkout is the authority, and a stale name there means every call
    # comes back 400 `invalid connection profile` — after the key is spent, not
    # before. Read the list rather than trusting the URL, which is how
    # `profile=claude` survived several releases while `@names` had no such entry.
    profile = url.split("profile=")[1].split("&")[0] if "profile=" in url else None
    profiles_ex = ROOT.parent / "lib" / "upscrape_web" / "mcp" / "profiles.ex"
    if profile and profiles_ex.exists():
        names = re.search(r"@names\s+~w\(([^)]*)\)", profiles_ex.read_text())
        accepted = names.group(1).split() if names else []
        if accepted and profile not in accepted:
            warn(
                f".mcp.json asks for profile={profile}, which UpscrapeWeb.MCP.Profiles does not "
                f"accept (valid: {', '.join(sorted(accepted))}). With that code deployed the endpoint "
                f"answers 400 invalid_request before any tool is listed"
            )

# the marketplace entries are what /plugin marketplace add shows
for market in (".claude-plugin", ".codex-plugin", ".cursor-plugin"):
    path = ROOT / market / "marketplace.json"
    if not path.exists():
        fail(f"{market}/marketplace.json missing")
        continue
    data = json.loads(path.read_text())
    entry = (data.get("plugins") or [{}])[0]
    if entry.get("name") != name:
        fail(f"{market}/marketplace.json plugin name {entry.get('name')!r} != plugin.json {name!r}")
    if not entry.get("description"):
        fail(f"{market}/marketplace.json plugin entry has no description")
    if entry.get("version") and entry["version"] != version:
        warn(f"{market}/marketplace.json version {entry['version']} != plugin.json {version}")

for manifest in (".codex-plugin/plugin.json", ".cursor-plugin/plugin.json"):
    path = ROOT / manifest
    if not path.exists():
        warn(f"{manifest} missing")
        continue
    data = json.loads(path.read_text())
    if data.get("version") != version:
        fail(f"{manifest} version {data.get('version')} != plugin.json {version}")
    if data.get("name") != name:
        fail(f"{manifest} name {data.get('name')!r} != plugin.json {name!r}")

# 1b. release state ----------------------------------------------------------
# The bundle is released as a plugin: the manifests and CHANGELOG must agree, or
# a marketplace gets a version that does not match the tag.
release = ROOT / "tools" / "release.py"
if release.exists():
    import subprocess
    proc = subprocess.run([sys.executable, str(release), "check"], capture_output=True, text=True)
    if proc.returncode != 0:
        fail("release check failed: " + (proc.stdout + proc.stderr).strip())
else:
    warn("tools/release.py missing; version and CHANGELOG are unchecked")

# 2. skills ------------------------------------------------------------------
skills_dir = ROOT / "skills"
skill_dirs = sorted(p for p in skills_dir.iterdir() if p.is_dir()) if skills_dir.exists() else []
if not skill_dirs:
    fail("no skills found under skills/")

declared = set()
for d in skill_dirs:
    sk = d / "SKILL.md"
    if not sk.exists():
        fail(f"{d.name}: SKILL.md missing")
        continue
    declared.add(d.name)
    text = sk.read_text()
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if not match:
        fail(f"{d.name}: no frontmatter")
        continue
    front, body = match.group(1), text[match.end():]
    parse_frontmatter(d.name, front)

    keys = [line.split(":", 1)[0] for line in front.splitlines() if re.match(r"^[a-z-]+:", line)]
    for key in keys:
        if key not in ALLOWED_FRONTMATTER:
            fail(f"{d.name}: frontmatter key {key!r} is not allowed by the Agent Skills spec")

    nm = re.search(r"^name:\s*(.+)$", front, re.M)
    if not nm:
        fail(f"{d.name}: frontmatter has no name")
    elif nm.group(1).strip() != d.name:
        fail(f"{d.name}: name {nm.group(1).strip()!r} does not match its folder")
    elif len(d.name) > 64 or not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", d.name):
        fail(f"{d.name}: name must be kebab-case and at most 64 characters")

    ds = re.search(r"^description:\s*(.+)$", front, re.M)
    if not ds:
        fail(f"{d.name}: frontmatter has no description")
    else:
        desc = ds.group(1).strip()
        if len(desc) > 1 and desc[0] == desc[-1] and desc[0] in {'"', "'"}:
            desc = desc[1:-1]
        if len(desc) > 1024:
            fail(f"{d.name}: description is {len(desc)} chars, limit is 1024")
        if len(desc) < 40:
            warn(f"{d.name}: description is very short")
        if not desc.lower().startswith(("use when", "use this")):
            warn(f"{d.name}: description does not start with a trigger phrase")
    if not re.search(r"^license:", front, re.M):
        warn(f"{d.name}: no license line")
    if not re.search(r"^metadata:", front, re.M):
        warn(f"{d.name}: no metadata block")

    headings = [h.strip() for h in re.findall(r"^## +(.+)$", body, re.M)]
    dupes = {h for h in headings if headings.count(h) > 1}
    if dupes:
        fail(f"{d.name}: duplicated section heading(s): {sorted(dupes)}")
    if len(headings) < 3:
        warn(f"{d.name}: only {len(headings)} section headings")
    if len(body) < 400:
        warn(f"{d.name}: body is thin ({len(body)} chars)")

    for ref in sorted(set(re.findall(r"`([a-zA-Z0-9_./-]+\.(?:md|html|py|json))`", body))):
        if "/" in ref and not (d / ref).exists():
            fail(f"{d.name}: references missing file {ref}")

    # 2b. a bundled script's own VERSION must match the skill's frontmatter.
    # These drifted once (script 0.2.0, skill 0.4.0) and data.json carried the stale one.
    ver = re.search(r"^\s+version:\s*[\"']?([0-9]+\.[0-9]+\.[0-9]+)", front, re.M)
    if ver:
        for script in sorted((d / "scripts").glob("*.py")) if (d / "scripts").exists() else []:
            sv = re.search(r"^VERSION\s*=\s*[\"']([0-9]+\.[0-9]+\.[0-9]+)[\"']", script.read_text(), re.M)
            if sv and sv.group(1) != ver.group(1):
                fail(f"{d.name}: scripts/{script.name} VERSION {sv.group(1)} != SKILL.md {ver.group(1)}")

    # 3. tools named in a skill must be on the connection's surface
    for tool in sorted(set(re.findall(r"\bupscrape_[a-z_]+", body))):
        if tool not in SURFACE:
            fail(f"{d.name}: names {tool}, which is not on the claude surface")

# every declared skill must be listed once in the README table
readme = (ROOT / "README.md").read_text() if (ROOT / "README.md").exists() else ""
if not readme:
    fail("README.md missing")
for skill in sorted(declared):
    if f"`{skill}`" not in readme:
        warn(f"README.md does not mention the {skill} skill")

# 4. catalogue -----------------------------------------------------------------
caps, slow, platforms = {}, {}, set()
if CATALOGUE.exists():
    for platform in json.loads(CATALOGUE.read_text()).get("platforms", []):
        platforms.add(platform["id"])
        for cap in platform.get("capabilities", []):
            caps[cap["id"]] = cap
            if (cap.get("timeout_ms") or 0) > 55000:
                slow[cap["id"]] = cap["timeout_ms"]
else:
    warn(f"catalogue snapshot not found at {CATALOGUE}; skipping capability checks")
if caps:
    print(f"catalogue: {len(caps)} capabilities from {CATALOGUE}")

# A skill's breadth is part of what it claims in its description. These floors
# are what each skill covered on 14 December 2026, after the audit found the job
# skill refusing three working sources; dropping below one means a source was
# quietly lost, which is a failing test rather than a shorter skill.
PLATFORM_FLOORS = {
    "hiring-signals": 9,
    "shop-prices": 18,
    "brand-pulse": 12,
    "property-market": 2,
    "competitor-ads": 3,
    "market-trends": 4,  # web.search and web.* share the "web" platform in the snapshot
}
if caps:
    for skill, floor in PLATFORM_FLOORS.items():
        d = skills_dir / skill
        if not d.exists():
            continue
        named = set()
        for path in d.rglob("*.md"):
            for cid in CAP_PAT.findall(path.read_text()):
                if cid in caps:
                    named.add(cid.split(".")[0])
        if len(named) < floor:
            fail(f"{skill}: names {len(named)} platforms, expected at least {floor} ({', '.join(sorted(named))})")

if caps:
    for path in sorted(skills_dir.rglob("*.md")):
        text = path.read_text()
        for cid in sorted(set(CAP_PAT.findall(text))):
            if cid in ID_IGNORE or NOT_AN_ID.search(cid):
                continue
            # Only a dotted token whose first segment is a real platform is a
            # capability claim. Field paths (snapshot.body.text), hosts
            # (www.brand.com) and booleans (page.has_more) are not.
            if cid.split(".")[0] not in platforms:
                continue
            if cid not in caps:
                fail(f"{path.relative_to(ROOT)}: unknown capability id {cid}")
    for d in skill_dirs:
        body = (d / "SKILL.md").read_text()
        used = {c for c in CAP_PAT.findall(body) if c in slow}
        for ref in sorted((d / "references").glob("*.md")) if (d / "references").exists() else []:
            used |= {c for c in CAP_PAT.findall(ref.read_text()) if c in slow}
        if used and "job_id" not in body:
            fail(f"{d.name}: uses {sorted(used)[:3]} (timeout above the execute wait) but never mentions job_id")

# 5. documented examples and their prices, checked live (opt-in) ---------------
# A reference table row is two claims at once: that this input is accepted, and
# that it costs this much. Neither is visible offline — the offline check only
# knows the capability id exists. It cost real money once: competitor-ads said
# Google bill "5 per page" when 5 needs an explicit `limit` and the schema
# default bills 10. `prepare` is free, so --live asks the real API.
if "--live" in sys.argv:
    import json as _json
    import urllib.error
    import urllib.request

    endpoint = os.environ.get("UPSCRAPE_MCP_URL") or "https://data.upscrape.com/mcp?profile=claude"
    key = os.environ.get("UPSCRAPE_API_KEY", "")
    examples = price_checks = price_matches = 0

    def prepare(cap: str, given: dict) -> dict:
        import time
        global endpoint
        body = _json.dumps(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "tools/call",
                "params": {"name": "upscrape_prepare", "arguments": {"capability": cap, "input": given}},
            }
        ).encode()
        for attempt in range(5):
            req = urllib.request.Request(endpoint, data=body, method="POST")
            req.add_header("Content-Type", "application/json")
            req.add_header("Accept", "application/json, text/event-stream")
            req.add_header("Authorization", f"Bearer {key}")
            # The edge refuses the Python-urllib default agent with a 403.
            req.add_header("User-Agent", "upscrape-plugin-validator/1.0")
            try:
                with urllib.request.urlopen(req, timeout=45) as response:
                    raw = response.read().decode()
                break
            except urllib.error.HTTPError as exc:
                if exc.code == 400 and "profile=claude" in endpoint:
                    warn(
                        "--live: the server rejected ?profile=claude (400); retrying the documented examples "
                        "on the standard endpoint without the profile"
                    )
                    endpoint = endpoint.replace("?profile=claude", "")
                    continue
                if exc.code == 429 and attempt < 4:
                    time.sleep(3 * (attempt + 1))
                    continue
                raise
        # The server answers JSON; some deployments answer SSE. Accept both.
        payload = None
        for line in raw.splitlines():
            if line.startswith("data: "):
                payload = _json.loads(line[6:])
                break
        if payload is None:
            try:
                payload = _json.loads(raw)
            except ValueError:
                return {"raw": raw[:200]}
        text = (payload.get("result", {}).get("content") or [{}])[0].get("text", "{}")
        try:
            return _json.loads(text)
        except ValueError:
            return {"raw": text}

    if not key:
        warn("--live needs UPSCRAPE_API_KEY in the environment; skipped the example and price checks")
    else:
        import time

        for path in sorted(skills_dir.rglob("*.md")):
            if path.name == "SKILL.md":
                continue
            for cap, given, claimed in table_claims(path.read_text()):
                if cap not in caps:
                    continue
                time.sleep(0.8)  # the server rate-limits back-to-back prepare calls
                try:
                    answer = prepare(cap, given)
                except (urllib.error.URLError, OSError) as exc:
                    warn(f"--live could not reach the API for {cap}: {exc}")
                    continue
                examples += 1
                if answer.get("ready") is False:
                    fail(
                        f"{path.relative_to(ROOT)}: documented input for {cap} is not accepted: "
                        f"{answer.get('validation_errors') or answer.get('missing_fields') or answer.get('problems') or answer} {given}"
                    )
                    continue
                quoted = (answer.get("pricing") or {}).get("credits")
                if claimed is not None:
                    price_checks += 1
                    if quoted == claimed:
                        price_matches += 1
                    else:
                        fail(
                            f"{path.relative_to(ROOT)}: {cap} is documented at {claimed} credits "
                            f"for {given}, but prepare quotes {quoted}"
                        )
        print(f"documented examples checked live: {examples}  |  price checks: {price_checks}  |  matched: {price_matches}")

print(
    f"skills checked: {len(skill_dirs)}  |  catalogue ids: {len(caps)}  |  slow capabilities: {len(slow)}"
)
for warning in warnings:
    print("WARN", warning)
for error in errors:
    print("FAIL", error)
print("RESULT:", "PASS" if not errors else f"{len(errors)} failure(s)")
sys.exit(1 if errors else 0)
