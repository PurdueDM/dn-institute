---
title: "ADR-0022: Knowledge Vault — Obsidian Mindpalace"
date: 2026-06-10
status: "accepted"
deciders: ["Boutwell Family Trust", "Bask Tech LLC"]
consulted: ["Bask AI Services LLC"]
informed: ["All Bask entities"]
tags: ["documentation", "knowledge-management", "obsidian", "tooling"]
mermaid: false
---

## Context and Problem Statement

The Bask platform's permanent record — 22 ADRs, technical specs, regulatory
analyses, land strategy, network plans — lives as Hugo markdown in
`content/bask/`. Hugo renders it as a website, but a website is a poor medium
for *exploring* a decision graph: there are no backlinks, no graph view, and
no way to see which decisions depend on which.

The family requested a "mindpalace": a navigable knowledge graph over the
entire decision record, usable offline and locally, that stays in sync with
the canonical Hugo content.

## Decision Drivers

- `content/bask/` must remain the single source of truth — no second place to edit
- Decision relationships (ADR → ADR, spec → ADR) should be visible as a graph
- Must work offline with zero infrastructure (no server, no database)
- Regenerable at any time as content evolves

## Considered Options

1. **Generated Obsidian vault** — a build step converts Hugo content into an
   Obsidian-compatible vault with `[[wiki-links]]`
2. **Hand-maintained Obsidian vault** — a separate vault edited in parallel
3. **Obsidian-as-source** — author in Obsidian, publish to Hugo via converter
4. **Hosted knowledge tools** (Notion, Confluence) — import the content

## Decision

**Option 1 — Generated Obsidian vault.**

`tools/bask_vault/generate_vault.py` (CLI: `poetry run bask-vault`) reads
`content/bask/`, converts Hugo relative links to Obsidian `[[wiki-links]]`,
adds aliases and tags for graph queries, and writes the vault to
`vault/bask/` with:

- `HOME.md` — entry point with the full ADR quick-reference table
- `.obsidian/graph.json` — colour-coded node groups per section
- One note per content page, mirroring the section structure

The generated vault is committed so it is browsable on GitHub and cloneable
without running the generator.

## Rationale

- Hugo content stays canonical; the vault is a pure derivative — drift is
  impossible because the vault is never hand-edited
- Obsidian computes backlinks and the graph automatically from wiki-links;
  the generator only needs to emit correct links
- Mermaid diagrams and LaTeX in the content render natively in Obsidian
- Zero infrastructure: the vault is a folder of markdown files

## Consequences

- The vault must be regenerated after content changes
  (`poetry run bask-vault --clean`); a CI step can automate this later
- Vault edits are lost on regeneration — by design; all edits go to
  `content/bask/`
- Repository size grows by the vault copy (~250 KB — acceptable)

## Alternatives Rejected

- **Hand-maintained vault (2):** guaranteed drift between vault and site
- **Obsidian-as-source (3):** inverts the toolchain; Hugo shortcodes
  (KaTeX, Mermaid frontmatter flags) have no Obsidian equivalent on the
  authoring side
- **Hosted tools (4):** external dependency, no offline use, export lock-in
