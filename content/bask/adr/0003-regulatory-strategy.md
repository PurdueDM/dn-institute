---
title: "ADR-0003: Regulatory Strategy"
date: 2026-05-20
status: "accepted"
deciders: ["Boutwell Family Trust", "Bask Capital LLC"]
consulted: ["Outside Counsel — REQUIRED before any token sale"]
informed: ["All Bask entities"]
tags: ["regulatory", "sec", "reg-d", "reg-s", "securities", "utility-token"]
mermaid: false
---

## Context and Problem Statement

Bask sells tokens that represent future power capacity rights. Depending on how they are structured and marketed, these tokens may be classified as securities under US law (and equivalent laws globally), triggering registration and disclosure requirements that could halt operations. The regulatory strategy must be established before any token sale begins.

## Decision Drivers

- **Hard gate**: Outside counsel opinion letter is MANDATORY before first token sale
- Must enable mass-market reach (not limited to US accredited investors only)
- Must support global distribution (non-US buyers)
- Must be legally defensible under the Howey Test
- Annual holding fees and revenue share must not inadvertently create a security

## Considered Options

1. **Single product — security token** (Reg D only, accredited investors, 12-month lock-up)
2. **Single product — utility token** (no revenue share, pure capacity reservation)
3. **Two-product structure** — separate utility token and investment product
4. **Regulation A+** (retail, up to $75M, full filing, slow)
5. **Regulation CF** (crowdfunding, up to $5M, any investor, fastest for early sites)

## Decision Outcome

Chosen option: **Two-product structure** — legally distinct products for different investor segments.

### Product A — "Bask Charge Token" (NOT a security)

Pure utility token. No revenue share. No equity. No voting. The right to consume charging capacity at a designated Bask site — identical in legal structure to buying a gym membership 12 months in advance.

**Howey Test Analysis:**
| Prong | Analysis | Result |
|-------|----------|--------|
| Investment of money | Yes — token purchased with USD/crypto | ✓ meets prong |
| Common enterprise | Arguable — pooled infrastructure | ⚠ gray area |
| Expectation of profits | NO — token is for personal consumption, not investment | ✗ fails prong |
| From efforts of others | Irrelevant if prong 3 fails | ✗ fails prong |

Result: Charge Token likely NOT a security. Must be confirmed by counsel.

**Marketing rules — mandatory:**

| Say This ✅ | Never Say This ❌ |
|------------|-----------------|
| "Reserve charging capacity" | "Invest in Bask" |
| "Lock in your rate today" | "Expected return of X%" |
| "Use or trade your capacity" | "Profit from the network" |
| "Pre-purchase at $X/MWh" | "Token price will appreciate" |

### Product B — "Bask Power Share" (Security — Reg D 506(c))

Full investment product: stall/rack ownership + 30% revenue share for 20 years. Treated as a security.

- **US**: Reg D Rule 506(c) — accredited investors only, general solicitation permitted, Form D within 15 days of first sale, 12-month lock-up per Rule 144
- **International**: Reg S safe harbor (see ADR-0019)
- **Reg CF (supplemental)**: For early community ownership of first 1–3 sites, up to $5M from any investor via registered funding portal (Wefunder/Republic)
- **Reg A+ (future)**: File when ready for retail investment product at scale (up to $75M, Tier 2)

### Hard Gates (Cannot be bypassed)

1. Outside counsel opinion letter before first token sale (both Product A and B)
2. KYC/AML for all Product B purchasers (BaskCompliance.sol oracle)
3. Accreditation verification for all US Product B purchasers
4. Form D filed within 15 days of first US Product B sale
5. All marketing materials reviewed by counsel before publication

### Positive Consequences

- Product A (Charge Token) opens mass-market distribution with minimal compliance overhead
- Product B (Power Share) provides the investment product accredited investors expect
- Two-product structure is used by other energy infrastructure companies (precedent exists)
- Reg CF enables community ownership narrative for early sites

### Negative Consequences / Trade-offs

- Maintaining two legally distinct products increases operational complexity
- Product A must NEVER be marketed as an investment — requires ongoing marketing review
- Reg D lock-up limits secondary market liquidity for Product B for 12 months

## Links

- Related ADR: [ADR-0019 — Global Offering Structure](../0019-global-token-offering-structure/)
- Related ADR: [ADR-0001 — Token Standard](../0001-rwa-token-standard/)
- Related ADR: [ADR-0015 — Pricing](../0015-go-to-market-and-pricing/)
