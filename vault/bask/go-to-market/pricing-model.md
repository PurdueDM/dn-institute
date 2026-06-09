---
aliases:
- Pricing Model
date: '2026-05-20'
description: All-in pricing for Bask Charge Tokens and Power Share stalls, including
  land amortization and construction financing assumptions.
tags:
- bask
- go-to-market
title: Pricing Model
---


## Philosophy

Pre-sale pricing is set at a **pre-construction discount** — buyers accept development-stage risk (site not yet built) in exchange for early-bird pricing that is well below what the same stall would cost post-construction. The discount compensates for: waiting 18 months, illiquidity during Reg D lock-up, and construction execution risk.

Battery and solar CapEx are NOT included in the stall pre-sale price. They are financed via:
1. Construction debt (60% LTV against proven site revenue)
2. Boutwell Holdings equity injection
3. Grant funding (DOE, state green bank, CDFI)

Stall buyers fund: charger hardware. Boutwell Holdings funds: land + battery + solar + civil.

---

## Bask Charge Token (Product A — Utility)

**Price: $200 per MWh capacity right**

| Input | Value |
|-------|-------|
| Retail EV charging rate (MCS) | $0.55/kWh = $550/MWh |
| Pre-sale token price | $200/MWh |
| Discount to retail | 64% below retail |
| Minimum purchase | 10 tokens = $2,000 |
| Lock-up | None (utility token) |

**Value to buyer:** Lock in capacity at 36 cents on the dollar vs. retail. Use to charge your truck fleet at $200/MWh instead of $550/MWh — or trade/sell on the Bask Marketplace when tokens appreciate toward retail rate.

**Token supply per site per vintage year:**
- IND-001 Phase 1 MCS: ~4,599 MWh/year × 3 chargers / utilization headroom → initial supply capped at 80% of annual capacity = 3,679 tokens
- Priced at $200 each = $735,800 potential from Charge Token pre-sales alone

---

## Power Share Stalls (Product B — Investment)

### Pricing Inputs

| Component | MCS | Rapid DC | Level 2 | DC Rack |
|-----------|-----|----------|---------|---------|
| Charger hardware (installed) | $600,000 | $80,000 | $15,000 | $60,000 |
| Pre-construction discount | 42% | 42% | 42% | 42% |
| **Pre-sale price** | **$348,000** | **$46,400** | **$8,700** | **$34,800** |
| Post-construction list price | $500,000 | $80,000 | $15,000 | $60,000 |

### IND-001 Phase 1 Pre-Sale Revenue Potential

| Unit | Count | Pre-Sale Price | Total |
|------|-------|----------------|-------|
| MCS stalls | 3 | $348,000 | $1,044,000 |
| Rapid DC stalls | 5 | $46,400 | $232,000 |
| Level 2 stalls | 10 | $8,700 | $87,000 |
| DC racks | 2 | $34,800 | $69,600 |
| Charge Tokens | 3,679 MWh | $200 | $735,800 |
| **Total pre-sale potential** | | | **$2,168,400** |

This $2.2M funds: land option ($100K), design ($300K), legal/compliance ($200K), equipment deposits ($800K), and a working capital buffer — enough to execute milestones 1–4 before construction debt closes.

---

## Annual Fee Structure (Land Amortization)

Land cost is recovered as an annual fee, NOT in the stall price. This keeps the pre-sale price accessible while ensuring Boutwell Holdings is fully compensated for land acquisition.

### IND-001 Phase 1 Fee Breakdown Per MCS Stall

| Fee | Annual Amount | Paid To | Starts |
|-----|--------------|---------|--------|
| Land lease | $160,000 | Bask IND-001 Land LLC → Holdings | At land purchase |
| Operations & maintenance | $15,000 | Bask Energy LLC | At site open |
| Platform / AI services | 2% of gross revenue | Bask Capital + Bask AI Services | At site open |
| **Total annual (Year 1)** | **~$191,780** | Multiple Boutwell entities | — |

**Note:** The $160K/stall/year land fee is high in Phase 1 because only 3 MCS stalls share the land cost. At Flagship scale (20 MCS stalls), the land fee drops to ~$24K/stall/year — this is the economy of scale that makes additional stall sales so valuable to early buyers.

### Net to MCS Stall Owner (IND-001 Phase 1, Year 1 at 30% utilization)

```
Gross revenue per stall:     $742,005/year  (500kW × 8,760h × 0.30 × $0.565/kWh blended)
30% revenue share:           $222,602/year
Less: land lease fee:       ($160,000/year)
Less: O&M fee:               ($15,000/year)
Less: platform fee (2%):     ($14,840/year)
Net to stall owner:           $32,762/year

On $348K pre-sale investment: 9.4% net yield Year 1
As utilization grows to 35%: yield improves to ~$60K/year (17.2%)
As more stalls added (land fee drops): yield improves further
```

### 10-Year Projection (MCS Stall, IND-001)

| Year | Utilization | Gross/Stall | 30% Share | Fees | Net/Stall |
|------|-------------|-------------|-----------|------|-----------|
| 1 | 30% | $742K | $222K | $190K | $32K |
| 2 | 35% | $866K | $260K | $185K | $75K |
| 3 | 40% (+ more stalls added, fee drops) | $990K | $297K | $40K | $257K |
| 5 | 45% | $1,113K | $334K | $42K | $292K |
| 10 | 50% | $1,237K | $371K | $45K | $326K |

---

## Construction Financing

The gap between pre-sale proceeds ($2.2M) and total CapEx ($35M) is bridged:

| Source | Amount | Notes |
|--------|--------|-------|
| Pre-sale proceeds | $2.2M | Held in escrow; released at milestones |
| Construction debt (60% LTV) | $21M | Secured by site asset value; drawn at milestones |
| Boutwell Holdings equity | $10M | Land value ($12M) minus option deposit ($100K) + working capital |
| DOE / state grants | $1.8M | NEVI program, Indiana green bank, federal clean energy grants |
| **Total** | **$35M** | Covers full Phase 1 CapEx |

---

## Charge Token Secondary Market Pricing

Bask Charge Tokens are freely tradeable after purchase. Secondary market price is determined by supply/demand on the Bask Marketplace. Expected price behavior:

- **Pre-open:** $200 (pre-sale price) → slight discount possible as some buyers sell early
- **Post-open:** Converges toward $450–$500/MWh (below retail $550, above pre-sale)
- **At scale (many sites):** Flex point utility value increases → tokens trade at premium to pre-sale

Bask does not guarantee secondary market prices. All secondary market language is strictly controlled per ADR-0003.
