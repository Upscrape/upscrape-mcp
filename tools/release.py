#!/usr/bin/env python3
"""Version and tag the plugin bundle on its own cadence.

The bundle ships inside the API repository, but it is released as a plugin: a
marketplace pins a version and a tag, not a commit on somebody else's branch.
This keeps the three manifests in step, keeps CHANGELOG.md honest, and prints
the one tag name that matches the version.

Usage
    python3 tools/release.py check                 # are the manifests in step?
    python3 tools/release.py bump minor "reason"   # 0.4.0 -> 0.5.0, changelog entry
    python3 tools/release.py bump patch "reason"
    python3 tools/release.py bump 0.6.2 "reason"   # explicit version
    python3 tools/release.py tag                   # print plugin-<version>

`check` is also run by validate_plugin.py, so a half-bumped bundle fails there
rather than at a marketplace.
"""
import datetime
import json
import pathlib
import re
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
MANIFESTS = [
    ROOT / ".claude-plugin" / "plugin.json",
    ROOT / ".codex-plugin" / "plugin.json",
    ROOT / ".cursor-plugin" / "plugin.json",
]
MARKETS = [
    ROOT / ".claude-plugin" / "marketplace.json",
    ROOT / ".codex-plugin" / "marketplace.json",
    ROOT / ".cursor-plugin" / "marketplace.json",
]
CHANGELOG = ROOT / "CHANGELOG.md"
SEMVER = re.compile(r"^\d+\.\d+\.\d+$")


def load(path):
    return json.loads(path.read_text())


def save(path, data):
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")


def versions():
    return [(p.relative_to(ROOT).as_posix(), load(p).get("version")) for p in MANIFESTS]


def fail(msg):
    print(f"FAIL {msg}")
    sys.exit(1)


def cmd_check():
    seen = versions()
    values = {v for _, v in seen}
    if len(values) != 1:
        fail("manifests disagree on version: " + ", ".join(f"{n}={v}" for n, v in seen))
    version = values.pop()
    if not SEMVER.match(str(version)):
        fail(f"version {version!r} is not semver")
    for path in MARKETS:
        for entry in load(path).get("plugins", []):
            if "version" in entry and entry["version"] != version:
                fail(f"{path.relative_to(ROOT)} plugin entry version {entry['version']} != {version}")
    if CHANGELOG.exists():
        heads = re.findall(r"^##\s+(\d+\.\d+\.\d+)", CHANGELOG.read_text(), re.M)
        if heads and heads[0] != version:
            fail(f"CHANGELOG.md newest entry is {heads[0]}, manifest is {version}")
    print(f"OK version {version} across {len(MANIFESTS)} manifests")
    return version


def next_version(current, part):
    if SEMVER.match(part):
        return part
    major, minor, patch = (int(x) for x in current.split("."))
    if part == "major":
        return f"{major + 1}.0.0"
    if part == "minor":
        return f"{major}.{minor + 1}.0"
    if part == "patch":
        return f"{major}.{minor}.{patch + 1}"
    fail(f"unknown bump {part!r}; use major, minor, patch or an explicit x.y.z")


def cmd_bump(part, reason):
    current = cmd_check()
    new = next_version(current, part)
    for path in MANIFESTS:
        data = load(path)
        data["version"] = new
        save(path, data)
    for path in MARKETS:
        data = load(path)
        changed = False
        for entry in data.get("plugins", []):
            if "version" in entry:
                entry["version"] = new
                changed = True
        if changed:
            save(path, data)
    today = datetime.date.today().isoformat()
    entry = f"## {new} — {today}\n\n{reason.strip()}\n\n"
    if CHANGELOG.exists():
        text = CHANGELOG.read_text()
        # keep the title block above the newest release
        if text.startswith("# "):
            head, _, rest = text.partition("\n\n")
            CHANGELOG.write_text(head + "\n\n" + entry + rest.lstrip("\n"))
        else:
            CHANGELOG.write_text(entry + text)
    else:
        CHANGELOG.write_text(entry)
    print(f"bumped {current} -> {new}")
    print(f"tag: plugin-{new}")
    print("next: python3 tools/validate_plugin.py && git add -A claude-plugin && git commit")


def cmd_tag():
    print(f"plugin-{cmd_check()}")


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args or args[0] == "check":
        cmd_check()
    elif args[0] == "tag":
        cmd_tag()
    elif args[0] == "bump":
        if len(args) < 3:
            fail('usage: release.py bump <major|minor|patch|x.y.z> "<what changed>"')
        cmd_bump(args[1], " ".join(args[2:]))
    else:
        fail(f"unknown command {args[0]!r}")
