"""
Bask Mindpalace — Obsidian Vault Generator

Reads content/bask/ Hugo markdown, converts Hugo relative links to
Obsidian [[wiki-links]], and writes a navigable vault to vault/bask/.

Features:
  - Hugo `../slug/` links → `[[Page Title]]` wiki-links
  - ADR cross-references become graph edges Obsidian can visualise
  - Adds `aliases` and `tags` that Obsidian dataview can query
  - Generates a HOME.md entry point with the full ADR graph
  - Writes .obsidian/graph.json with pre-set filter to show only Bask nodes

Usage:
  python -m tools.bask_vault.generate_vault [--src content/bask] [--out vault/bask]
  poetry run python tools/bask_vault/generate_vault.py
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from pathlib import Path
from typing import Iterator

import yaml  # pyyaml — already in pyproject.toml

# ─── Helpers ─────────────────────────────────────────────────────────────────

FRONTMATTER_RE = re.compile(r"^---\n(.*?)\n---\n", re.DOTALL)

# Matches Hugo relative links: [text](../some-slug/) or [text](some-slug/)
HUGO_LINK_RE = re.compile(r"\[([^\]]+)\]\((?:\.\./)?([a-z0-9-]+)/?(?:#[^\)]*)?\)")

# Matches Hugo-style section relative links: [text](../adr/0001-rwa-token-standard/)
HUGO_SECTION_RE = re.compile(r"\[([^\]]+)\]\((?:\.\./)?([a-z-]+)/([a-z0-9-]+)/?(?:#[^\)]*)?\)")


def read_md(path: Path) -> tuple[dict, str]:
    """Return (frontmatter_dict, body_text) for a markdown file."""
    raw = path.read_text(encoding="utf-8")
    m = FRONTMATTER_RE.match(raw)
    if m:
        fm = yaml.safe_load(m.group(1)) or {}
        body = raw[m.end():]
    else:
        fm = {}
        body = raw
    return fm, body


def slug_to_title(slug: str) -> str:
    """Convert a file slug like '0001-rwa-token-standard' to display title."""
    # Strip leading ADR numbers: '0001-rwa...' → 'rwa-token-standard'
    cleaned = re.sub(r"^\d{4}-", "", slug)
    return cleaned.replace("-", " ").title()


def hugo_to_wikilink(match: re.Match, slug_map: dict[str, str]) -> str:
    """Replace a Hugo link with an Obsidian [[wiki-link]]."""
    text = match.group(1)
    slug = match.group(2) if len(match.groups()) == 2 else match.group(3)
    # Look up the actual note title from the slug map
    title = slug_map.get(slug, slug_to_title(slug))
    if text == title:
        return f"[[{title}]]"
    return f"[[{title}|{text}]]"


def convert_links(body: str, slug_map: dict[str, str]) -> str:
    """Replace all Hugo-style links with Obsidian wiki-links."""
    # Section links first (longer pattern)
    def repl_section(m: re.Match) -> str:
        text = m.group(1)
        slug = m.group(3)
        title = slug_map.get(slug, slug_to_title(slug))
        return f"[[{title}|{text}]]" if text != title else f"[[{title}]]"

    body = HUGO_SECTION_RE.sub(repl_section, body)

    def repl_simple(m: re.Match) -> str:
        return hugo_to_wikilink(m, slug_map)

    body = HUGO_LINK_RE.sub(repl_simple, body)
    return body


def obsidian_frontmatter(fm: dict, extra_tags: list[str] | None = None) -> str:
    """Serialise frontmatter with Obsidian-friendly fields."""
    out: dict = {}
    if "title" in fm:
        out["title"] = fm["title"]
    if "date" in fm:
        out["date"] = str(fm["date"])
    if "description" in fm:
        out["description"] = fm["description"]

    # Merge tags
    existing = fm.get("tags", []) or []
    if isinstance(existing, str):
        existing = [existing]
    tags = list(existing) + (extra_tags or [])
    tags = list(dict.fromkeys(t.lower().replace(" ", "-") for t in tags))  # dedup
    if tags:
        out["tags"] = tags

    # Preserve ADR-specific fields
    for key in ("status", "deciders", "supersedes"):
        if key in fm:
            out[key] = fm[key]

    # Aliases so Obsidian can find ADRs by number
    if "title" in fm:
        title: str = fm["title"]
        aliases = [title]
        adr_m = re.match(r"ADR-(\d+)", title)
        if adr_m:
            aliases.append(f"ADR-{adr_m.group(1)}")
        out["aliases"] = aliases

    return "---\n" + yaml.dump(out, allow_unicode=True, default_flow_style=False) + "---\n\n"


# ─── Vault builder ───────────────────────────────────────────────────────────

class VaultBuilder:
    def __init__(self, src: Path, out: Path) -> None:
        self.src = src
        self.out = out
        self.slug_map: dict[str, str] = {}    # slug → display title
        self.notes: list[tuple[Path, dict, str]] = []  # (dest, fm, body)

    def build(self) -> None:
        self.out.mkdir(parents=True, exist_ok=True)

        # Pass 1: index all slugs → titles
        for md in self._iter_md():
            fm, _ = read_md(md)
            slug = md.stem if md.name != "_index" else md.parent.name
            title = fm.get("title") or slug_to_title(slug)
            self.slug_map[slug] = title
            # Also map parent-relative path
            self.slug_map[md.stem] = title

        # Pass 2: convert and write
        for md in self._iter_md():
            self._process(md)

        # HOME.md entry point
        self._write_home()

        # .obsidian settings
        self._write_obsidian_config()

        print(f"\nVault written to: {self.out}")
        print(f"Notes generated:  {len(list(self.out.rglob('*.md')))}")

    def _iter_md(self) -> Iterator[Path]:
        for md in sorted(self.src.rglob("*.md")):
            if md.name.startswith("."):
                continue
            yield md

    def _process(self, src_md: Path) -> None:
        fm, body = read_md(src_md)

        # Determine output path, mirroring src structure
        rel = src_md.relative_to(self.src)
        # Flatten _index.md → section name note
        if src_md.name == "_index.md":
            section = src_md.parent.name
            dest = self.out / rel.parent / f"{section}.md"
            if src_md.parent == self.src:  # top-level _index → HOME handled separately
                return
        else:
            dest = self.out / rel

        dest.parent.mkdir(parents=True, exist_ok=True)

        # Determine extra tags from path
        parts = list(rel.parts)
        extra_tags = ["bask"]
        if len(parts) > 1:
            extra_tags.append(parts[0])  # section name

        converted_body = convert_links(body, self.slug_map)
        new_fm = obsidian_frontmatter(fm, extra_tags)
        dest.write_text(new_fm + converted_body, encoding="utf-8")

    def _write_home(self) -> None:
        """Generate HOME.md — the Obsidian vault entry point."""
        sections = [
            ("ADRs (Decision Log)", "adr", "📋"),
            ("Corporate Structure", "corporate", "🏛"),
            ("Technical Specs", "specs", "⚙️"),
            ("Regulatory", "regulatory", "⚖️"),
            ("Go-to-Market", "go-to-market", "📣"),
            ("Land Strategy", "land-strategy", "🏗"),
            ("Network Plan", "network-plan", "🗺"),
            ("Agentic Operations", "agentic-ops", "🤖"),
            ("Sites", "sites", "📍"),
        ]

        lines = [
            "---",
            "title: Bask Platform — Mindpalace",
            "tags: [bask, home, index]",
            "aliases: [HOME, Bask Home]",
            "---",
            "",
            "# Bask Platform Mindpalace",
            "",
            "> The timeshare of the power industry. Pre-sell energy capacity as RWA tokens, "
            "fund construction from pre-sales, operate with agentic AI.",
            "",
            "## Knowledge Graph",
            "",
        ]

        for label, slug, icon in sections:
            # Link to section index note
            section_title = slug_to_title(slug)
            lines.append(f"- {icon} [[{section_title}|{label}]]")

        lines += [
            "",
            "## ADR Quick Reference",
            "",
            "| # | Decision | Status |",
            "|---|----------|--------|",
        ]

        # Pull ADR metadata for the table
        adr_dir = self.src / "adr"
        for adr_md in sorted(adr_dir.glob("0*.md")):
            fm, _ = read_md(adr_md)
            title  = fm.get("title", adr_md.stem)
            status = fm.get("status", "—")
            # Extract number
            num_m = re.match(r"ADR-(\d+)", title)
            num   = num_m.group(1) if num_m else "?"
            short = re.sub(r"^ADR-\d+:\s*", "", title)
            lines.append(f"| {num} | [[{title}\\|{short}]] | `{status}` |")

        lines += ["", "---", "", "*Generated by `tools/bask_vault/generate_vault.py`*", ""]

        home = self.out / "HOME.md"
        home.write_text("\n".join(lines), encoding="utf-8")

    def _write_obsidian_config(self) -> None:
        """Write minimal .obsidian/ config so the vault opens correctly."""
        obsidian_dir = self.out / ".obsidian"
        obsidian_dir.mkdir(exist_ok=True)

        # app.json — use wikilinks, show backlinks
        app = {
            "legacyEditor": False,
            "livePreview": True,
            "defaultViewMode": "preview",
            "newFileLocation": "folder",
            "newFileFolderPath": "",
        }
        (obsidian_dir / "app.json").write_text(json.dumps(app, indent=2))

        # graph.json — highlight Bask nodes
        graph = {
            "collapse-filter": False,
            "search": "",
            "showTags": True,
            "showAttachments": False,
            "hideUnresolved": False,
            "showOrphans": True,
            "collapse-color-groups": False,
            "colorGroups": [
                {"query": "tag:#adr",           "color": {"a": 1, "rgb": 14549992}},
                {"query": "tag:#specs",          "color": {"a": 1, "rgb": 3066993}},
                {"query": "tag:#regulatory",     "color": {"a": 1, "rgb": 16744320}},
                {"query": "tag:#land-strategy",  "color": {"a": 1, "rgb": 16724736}},
                {"query": "tag:#network-plan",   "color": {"a": 1, "rgb": 8388863}},
                {"query": "tag:#agentic-ops",    "color": {"a": 1, "rgb": 8421504}},
            ],
        }
        (obsidian_dir / "graph.json").write_text(json.dumps(graph, indent=2))

        # workspace.json — open HOME.md on vault open
        workspace = {
            "main": {
                "id": "main",
                "type": "split",
                "children": [{
                    "id": "leaf-home",
                    "type": "leaf",
                    "state": {"type": "markdown", "state": {"file": "HOME.md", "mode": "preview"}},
                }],
            }
        }
        (obsidian_dir / "workspace.json").write_text(json.dumps(workspace, indent=2))


# ─── CLI ─────────────────────────────────────────────────────────────────────

def main() -> None:
    parser = argparse.ArgumentParser(description="Generate Obsidian vault from content/bask/")
    parser.add_argument("--src", default="content/bask", help="Hugo content source directory")
    parser.add_argument("--out", default="vault/bask",   help="Obsidian vault output directory")
    parser.add_argument("--clean", action="store_true",  help="Delete output dir before generating")
    args = parser.parse_args()

    src = Path(args.src)
    out = Path(args.out)

    if not src.exists():
        print(f"Source not found: {src}")
        raise SystemExit(1)

    if args.clean and out.exists():
        shutil.rmtree(out)
        print(f"Cleaned: {out}")

    VaultBuilder(src, out).build()


if __name__ == "__main__":
    main()
