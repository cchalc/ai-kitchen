"""Build and render the skills index in docs/skills-index/.

    uv run python tools/skills_index.py scan [--dry-run]   # refresh index.yaml from this machine
    uv run python tools/skills_index.py render             # write docs/skills-index/README.md
    uv run python tools/skills_index.py check              # privacy guard only

`scan` reads what is installed locally (Claude Code plugins, loose skills in
~/.claude/skills and ~/.agents/skills, pi packages) and merges it into index.yaml.
Scanned fields are overwritten and curated fields (purpose, license, notes,
install, porting) are kept.

This repo is public, so nothing identifying leaves the machine unless it is
classified public:
- Each marketplace's visibility is curated under `marketplaces:`. A new marketplace
  lands as `unknown`, and unknown is treated as internal: plugin names only, no URL.
- A loose skill is listed by name only if a public `skill-repo` source claims it in
  `skills:`. Internal loose skills are counted per group. The skill -> group map is
  kept outside the repo in PRIVATE_MAP. Anything still unclassified is printed to
  stdout, never written.
"""

import argparse
import datetime
import difflib
import json
import pathlib
import re
import sys

import yaml

ROOT = pathlib.Path(__file__).resolve().parent.parent
INDEX = ROOT / "docs" / "skills-index" / "index.yaml"
README = ROOT / "docs" / "skills-index" / "README.md"

HOME = pathlib.Path.home()
PLUGINS = HOME / ".claude" / "plugins"
LOOSE_DIRS = [HOME / ".claude" / "skills", HOME / ".agents" / "skills"]
# ~/.agents/skills/{claude,claude-plugins} are generated link farms, not skills.
LOOSE_SKIP = {"claude", "claude-plugins", ".disabled"}
PI_HOME = HOME / ".pi" / "agent"
PRIVATE_MAP = HOME / ".config" / "ai-kitchen" / "skills-index-private.yaml"

# Fields `scan` owns. Everything else on an entry is curated and preserved.
SCANNED = {"kind", "marketplace", "repo", "path", "version", "skills", "claude_extras", "installed"}

GUARD = [
    (re.compile(r"/Users/|/home/[a-z]"), "absolute home path"),
    (re.compile(r"~/Projects|Projects/(Databricks|CoWork)"), "local project path"),
    (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"), "email address"),
    (re.compile(r"databricks-field-eng|databricks-eng|gitspoke|\.cloud\.databricks"), "internal host/org"),
]


# ---------- helpers ----------

class IndexDumper(yaml.SafeDumper):
    """Indent nested lists and write lists of plain strings inline, to keep diffs short."""

    def increase_indent(self, flow=False, indentless=False):
        return super().increase_indent(flow, False)


def _represent_list(dumper, data):
    flow = bool(data) and all(isinstance(x, str) for x in data)
    return dumper.represent_sequence("tag:yaml.org,2002:seq", data, flow_style=flow)


IndexDumper.add_representer(list, _represent_list)


def load_json(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {}


def frontmatter_name(skill_md):
    """Return the skill's frontmatter `name`, or its directory name."""
    text = skill_md.read_text(errors="replace")
    m = re.match(r"---\s*\n(.*?)\n---", text, re.S)
    if m:
        try:
            meta = yaml.safe_load(m.group(1)) or {}
            if isinstance(meta, dict) and meta.get("name"):
                return str(meta["name"]).strip()
        except yaml.YAMLError:
            n = re.search(r"^name:\s*['\"]?([\w:.-]+)", m.group(1), re.M)
            if n:
                return n.group(1)
    return skill_md.parent.name


def skills_in(root):
    """Skill names under root/skills, including nested skills/<category>/<skill>."""
    base = root / "skills"
    found = list(base.glob("*/SKILL.md")) + list(base.glob("*/*/SKILL.md")) if base.is_dir() else []
    return sorted({frontmatter_name(p) for p in found})


def github_slug(url):
    """'https://github.com/o/r.git' | 'github.com/o/r' | 'o/r' -> 'o/r'."""
    if not url:
        return None
    url = re.sub(r"^(git\+)?(git:|https?://|ssh://git@|git@)?(www\.)?github\.com[:/]", "", url.strip())
    url = re.sub(r"\.git$", "", url).strip("/")
    return url if re.fullmatch(r"[\w.-]+/[\w.-]+", url) else None


def first_sentence(text, limit=200):
    text = " ".join(str(text).split())
    m = re.match(r"(.+?[.!?])(\s|$)", text)
    text = m.group(1) if m else text
    return text if len(text) <= limit else text[: limit - 1].rsplit(" ", 1)[0] + "…"


def claude_extras(install_path):
    """Claude-Code-only parts of a plugin that don't port as plain SKILL.md."""
    extras = []
    for name, marker in [("agents", "agents"), ("commands", "commands"), ("hooks", "hooks"), ("mcp", ".mcp.json")]:
        if (install_path / marker).exists():
            extras.append(name)
    manifest = load_json(install_path / ".claude-plugin" / "plugin.json")
    for key in ("hooks", "mcpServers", "agents", "commands"):
        name = {"mcpServers": "mcp"}.get(key, key)
        if manifest.get(key) and name not in extras:
            extras.append(name)
    return sorted(extras)


# ---------- scan ----------

def scan_plugins(marketplace_vis):
    """Return (public plugin entries, {internal marketplace: [plugin names]})."""
    installed = load_json(PLUGINS / "installed_plugins.json").get("plugins", {})
    known = load_json(PLUGINS / "known_marketplaces.json")
    public, internal = {}, {}
    manifests = {}
    for key, records in sorted(installed.items()):
        plugin, _, mkt = key.partition("@")
        rec = max(records, key=lambda r: r.get("lastUpdated", ""))
        marketplace_vis.setdefault(mkt, "unknown")
        if marketplace_vis[mkt] != "public":
            internal.setdefault(mkt, []).append(plugin)
            continue
        mkt_info = known.get(mkt, {})
        mkt_repo = github_slug(mkt_info.get("source", {}).get("repo"))
        if mkt not in manifests:
            loc = pathlib.Path(mkt_info.get("installLocation", "/nonexistent"))
            manifests[mkt] = {p["name"]: p for p in load_json(loc / ".claude-plugin" / "marketplace.json").get("plugins", [])}
        src = manifests[mkt].get(plugin, {}).get("source")
        repo, path = mkt_repo, None
        if isinstance(src, str):
            path = src.removeprefix("./").strip("/") or None
        elif isinstance(src, dict):
            repo = github_slug(src.get("url") or src.get("repo")) or mkt_repo
            path = src.get("path")
        install_path = pathlib.Path(rec.get("installPath", "/nonexistent"))
        public[key] = {
            "kind": "claude-plugin",
            "marketplace": mkt,
            "repo": f"https://github.com/{repo}" if repo else None,
            "path": path,
            "version": rec.get("version"),
            "skills": skills_in(install_path),
            "claude_extras": claude_extras(install_path),
            "_mkt_repo": mkt_repo,
            "_description": manifests[mkt].get(plugin, {}).get("description")
            or load_json(install_path / ".claude-plugin" / "plugin.json").get("description"),
        }
    return public, {k: sorted(v) for k, v in internal.items()}


def scan_loose():
    """({skill name: skill dir}, [dangling link names]) for loose skills, deduped by name."""
    found, dangling = {}, []
    for base in LOOSE_DIRS:
        if not base.is_dir():
            continue
        for d in sorted(base.iterdir()):
            if d.name in LOOSE_SKIP:
                continue
            if d.is_symlink() and not d.exists():
                dangling.append(d.name)
            elif (d / "SKILL.md").is_file():
                found.setdefault(frontmatter_name(d / "SKILL.md"), d.resolve())
    return found, dangling


def scan_pi():
    """pi packages from settings.json, with the skills each one ships."""
    settings = load_json(PI_HOME / "settings.json")
    out = {}
    for pkg in settings.get("packages", []):
        spec = pkg["source"] if isinstance(pkg, dict) else pkg
        kind, _, name = spec.partition(":")
        if kind == "npm":
            root = PI_HOME / "npm" / "node_modules" / name
            pkg_repo = load_json(root / "package.json").get("repository")
            slug = github_slug(pkg_repo.get("url") if isinstance(pkg_repo, dict) else pkg_repo)
            repo = f"https://github.com/{slug}" if slug else None
        elif kind == "git" and github_slug(name):
            root = PI_HOME / "git" / name
            repo = f"https://github.com/{github_slug(name)}"
        else:
            continue
        skills = sorted({frontmatter_name(p) for p in root.rglob("SKILL.md") if "node_modules" not in p.relative_to(root).parts}) if root.is_dir() else []
        out[f"pi:{spec}"] = {"kind": "pi-package", "repo": repo, "skills": skills,
                             "_description": load_json(root / "package.json").get("description")}
    return out


def default_install(sid, e):
    slug = github_slug(e.get("repo"))
    if e["kind"] == "claude-plugin":
        plugin, _, mkt = sid.partition("@")
        cmds = {}
        if e.get("_mkt_repo"):
            cmds["claude-code"] = f"claude plugin marketplace add {e['_mkt_repo']} && claude plugin install {plugin}@{mkt}"
        if slug and e.get("skills"):
            cmds["other-agents"] = f"npx skills add {slug}"
        return cmds
    if e["kind"] == "pi-package":
        return {"pi": f"pi install {sid.removeprefix('pi:')}"}
    return {"other-agents": f"npx skills add {slug}"} if slug else {}


def scan(dry_run):
    doc = yaml.safe_load(INDEX.read_text()) if INDEX.exists() else {}
    doc.setdefault("marketplaces", {})
    doc.setdefault("porting", {})
    existing = {s["id"]: s for s in doc.get("sources", [])}

    public_plugins, internal_mkts = scan_plugins(doc["marketplaces"])
    observed = {**public_plugins, **scan_pi()}

    # Loose skills: claimed by a public skill-repo source, or an internal group, or unclassified.
    loose, dangling = scan_loose()
    claimed = {}
    for sid, s in existing.items():
        if s.get("kind") in ("skill-repo", "tool-installed"):
            for name in s.get("skills", []):
                claimed[name] = sid
    private = (yaml.safe_load(PRIVATE_MAP.read_text()) or {}).get("loose", {}) if PRIVATE_MAP.exists() else {}
    repo_skills, groups, unclassified = {}, {}, []
    for name in sorted(loose):
        if name in claimed:
            repo_skills.setdefault(claimed[name], []).append(name)
        elif name in private:
            groups[private[name]] = groups.get(private[name], 0) + 1
        else:
            unclassified.append(name)

    merged = []
    for sid in sorted(set(existing) | set(observed)):
        entry = dict(existing.get(sid, {"id": sid}))
        if sid in observed:
            scanned = observed[sid]
            for k in SCANNED:
                entry.pop(k, None)
            entry.update({k: v for k, v in scanned.items() if v not in (None, [], {}) and not k.startswith("_")})
            entry.setdefault("install", default_install(sid, scanned))
            if scanned.get("_description"):
                entry.setdefault("purpose", first_sentence(scanned["_description"]))
            entry["installed"] = True
        elif entry.get("kind") in ("skill-repo", "tool-installed"):
            present = repo_skills.get(sid, [])
            entry["installed"] = bool(present)
            if present:
                entry["skills"] = present
            if not entry.get("install"):
                entry["install"] = default_install(sid, entry)
        else:
            entry["installed"] = False
        merged.append(entry)

    doc["sources"] = merged
    doc["internal"] = {
        "marketplaces": internal_mkts,
        "loose_skill_groups": dict(sorted(groups.items())),
        "unclassified_loose_skills": len(unclassified),
    }
    doc["scanned"] = datetime.date.today().isoformat()
    out = "# Generated by tools/skills_index.py scan; curated fields are preserved. See README.md.\n" + yaml.dump(
        {k: doc[k] for k in ("scanned", "porting", "marketplaces", "sources", "internal")},
        Dumper=IndexDumper, sort_keys=False, width=110, allow_unicode=True)

    guard(out, INDEX.name)
    if dangling:
        print(f"{len(dangling)} dangling skill symlink(s) skipped:", ", ".join(dangling))
    if unclassified:
        print(f"{len(unclassified)} loose skill(s) unclassified (not written to the index):", ", ".join(unclassified))
        print(f"  add them to a public skill-repo source in {INDEX.relative_to(ROOT)}, or to `loose:` in {PRIVATE_MAP}")
    unknown = [m for m, v in doc["marketplaces"].items() if v == "unknown"]
    if unknown:
        print("marketplaces still `unknown` (treated as internal):", ", ".join(unknown))
    old = INDEX.read_text() if INDEX.exists() else ""
    if dry_run:
        sys.stdout.writelines(difflib.unified_diff(old.splitlines(True), out.splitlines(True), "index.yaml", "index.yaml (scanned)"))
        return
    INDEX.parent.mkdir(parents=True, exist_ok=True)
    INDEX.write_text(out)
    print(f"wrote {INDEX.relative_to(ROOT)} ({len(merged)} public sources)")


# ---------- render ----------

def render():
    doc = yaml.safe_load(INDEX.read_text())
    sources = [s for s in doc["sources"] if s.get("installed", True) or s.get("keep")]
    by_kind = {"claude-plugin": "Claude Code plugins", "skill-repo": "Skill repos (loose installs)",
               "tool-installed": "Installed by a tool", "pi-package": "pi packages"}
    L = ["<!-- Generated by tools/skills_index.py render from index.yaml. Do not edit by hand. -->", "",
         "# Skills index", "",
         "Every skill source installed on my machine, with where it comes from and how to put it back.",
         "Use it to rebuild a setup or to port skills into another agent (Gemini CLI, Codex, Grok Build, pi).",
         f"Last scanned: {doc.get('scanned', 'never')}. Edit `index.yaml`, then run `uv run python tools/skills_index.py render`.", "",
         "Public sources have full entries. Internal sources are listed by name only, at the end.", ""]

    L += ["## Summary", "", "| Source | Kind | Skills | Repo |", "|---|---|---|---|"]
    for s in sources:
        repo = f"[{github_slug(s['repo'])}]({s['repo']})" if s.get("repo") else ""
        L.append(f"| [{s['id']}](#{anchor(s['id'])}) | {s['kind']} | {len(s.get('skills', []))} | {repo} |")
    L.append("")

    for kind, title in by_kind.items():
        group = [s for s in sources if s["kind"] == kind]
        if not group:
            continue
        L += [f"## {title}", ""]
        for s in group:
            L += [f"### {s['id']}", ""]
            if s.get("purpose"):
                L += [s["purpose"], ""]
            facts = []
            if s.get("repo"):
                facts.append(f"**Repo:** {s['repo']}" + (f" (`{s['path']}`)" if s.get("path") else ""))
            if s.get("license"):
                facts.append(f"**License:** {s['license']}")
            if s.get("version"):
                facts.append(f"**Version:** {s['version']}")
            extras = s.get("claude_extras")
            facts.append("**Ports as plain SKILL.md:** " + (f"skills yes; also ships Claude-only {', '.join(extras)}" if extras else "yes"))
            L += [" · ".join(facts), ""]
            if s.get("skills"):
                L += ["**Skills:** " + ", ".join(f"`{n}`" for n in s["skills"]), ""]
            for agent, cmd in (s.get("install") or {}).items():
                L.append(f"- {agent}: `{cmd}`")
            if s.get("install"):
                L.append("")
            if s.get("notes"):
                L += [f"> {s['notes']}", ""]

    if doc.get("porting"):
        L += ["## Porting to other agents", "",
              "Most entries are plain Agent Skills (`<name>/SKILL.md` with `name`/`description` frontmatter).",
              "Hooks, subagents, slash commands and MCP servers are Claude Code plugin features and don't carry over.", ""]
        for agent, p in doc["porting"].items():
            L += [f"### {agent}", ""]
            for k, v in p.items():
                L.append(f"- **{k}:** {v}")
            L.append("")

    internal = doc.get("internal", {})
    L += ["## Internal (names only)", "",
          "Company-internal or private sources. No URLs, paths or descriptions by design; rebuild these from the private companion repo.", ""]
    for mkt, plugins in internal.get("marketplaces", {}).items():
        L.append(f"- **{mkt}** (marketplace): {', '.join(plugins)}")
    for grp, n in internal.get("loose_skill_groups", {}).items():
        L.append(f"- **{grp}** (loose skills): {n}")
    if internal.get("unclassified_loose_skills"):
        L.append(f"- *unclassified loose skills:* {internal['unclassified_loose_skills']}")
    L.append("")

    out = "\n".join(L)
    guard(out, README.name)
    README.write_text(out)
    print(f"wrote {README.relative_to(ROOT)}")


def anchor(text):
    return re.sub(r"[^\w\- ]", "", text.lower()).replace(" ", "-")


def guard(text, label):
    hits = [(n, why, line.strip()) for n, line in enumerate(text.splitlines(), 1) for rx, why in GUARD if rx.search(line)]
    if hits:
        for n, why, line in hits:
            print(f"{label}:{n}: {why}: {line[:120]}", file=sys.stderr)
        sys.exit(f"privacy guard failed for {label}; nothing written")


def main():
    ap = argparse.ArgumentParser(description="Build and render the skills index.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("scan").add_argument("--dry-run", action="store_true")
    sub.add_parser("render")
    sub.add_parser("check")
    args = ap.parse_args()
    if args.cmd == "scan":
        scan(args.dry_run)
    elif args.cmd == "render":
        render()
    else:
        for p in (INDEX, README):
            if p.exists():
                guard(p.read_text(), p.name)
        print("privacy guard: ok")


if __name__ == "__main__":
    main()
