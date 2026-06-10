---
aliases:
- Agent Roster
date: '2026-05-20'
description: All eight Bask AI Services agents — capabilities, tool sets, billing
  rates, and operational boundaries.
tags:
- bask
- agentic-ops
title: Agent Roster
---


## The Agentic Operations Stack

Eight specialized AI agents handle every business function within the Bask ecosystem. Each agent is an independent Claude-powered process billed to its consuming entity through Bask AI Services LLC. All agents share a common audit trail and report to the Fleet Agent orchestrator.

```mermaid
graph TD
    FA["Fleet Agent\n(Orchestrator)"]
    SA["Scout Agent\n(Site prospecting)"]
    DA["Design Agent\n(Engineering)"]
    PA["Procurement Agent\n(Equipment purchasing)"]
    OA["Ops Agent\n(Live monitoring)"]
    MA["Maintenance Agent\n(Preventive care)"]
    SLA["Sales Agent\n(Token pre-sales)"]
    MKT["Marketing Agent\n(Growth)"]
    FIN["Finance Agent\n(Accounting + compliance)"]

    FA --> SA
    FA --> DA
    FA --> PA
    FA --> OA
    FA --> MA
    FA --> SLA
    FA --> MKT
    FA --> FIN
```

**Model allocation:**
- Fleet Agent, Scout Agent, Design Agent: `claude-sonnet-4-6` (complex reasoning, multi-step analysis)
- Ops Agent, Maintenance Agent: `claude-haiku-4-5` (high-frequency, latency-sensitive)
- Sales Agent, Marketing Agent, Finance Agent: `claude-sonnet-4-6` (judgment-heavy, customer-facing)

---

## Agent 1 — Scout Agent

**Entity billed:** Bask Capital LLC  
**Rate:** $50/site report; $500/corridor sweep (50 exits)

### Capabilities

- Automated site prospecting across all US interstate exits (55,000 total)
- Five-dimensional scoring: truck volume, anchor proximity, solar irradiance, zoning compatibility, land cost
- ATTOM API: ownership lookup, assessed value, tax delinquency status
- NREL PVWatts API: solar irradiance at exact GPS coordinates
- FHWA freight analysis: truck volume per corridor segment
- Google Maps API: distance to nearest Pilot/Flying J/TA/Love's
- County GIS scraper: parcel boundaries, current zoning, owner of record
- Outputs: `SiteProspectReport` with score, parcel map, financial model stub, ADR auto-draft

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `fetch_nrel_sun_hours(lat, lon)` | NREL PVWatts v8 | Peak sun hours/day |
| `fetch_truck_volume(corridor_id)` | FHWA FAF5 | Trucks/day on segment |
| `fetch_parcel_data(lat, lon)` | ATTOM Property API | Owner, AV, tax status |
| `check_anchor_proximity(lat, lon)` | Google Maps Distance Matrix | Distance to nearest anchor |
| `score_site(site_data)` | Internal | Score 0–100 |
| `draft_adr_stub(site_report)` | Internal template | MADR-format draft |

### Boundaries

- Does not negotiate with sellers (hands off to broker)
- Does not commit option deposits (human approval gate at Stage 1)
- Escalates sites scoring ≥ 65 to Stage 1 pipeline; parks < 65 in watchlist

---

## Agent 2 — Design Agent

**Entity billed:** Bask Energy LLC  
**Rate:** $2,000/design package; $500/revision cycle

### Capabilities

- Site layout design based on parcel dimensions, zoning setbacks, and node type
- Power system sizing: runs `power_calc.py` for each site configuration
- Equipment specification: charger model, BESS model, solar array layout
- RFP generation: issues structured RFPs to engineering firms (civil, electrical, structural)
- Vendor proposal scoring: evaluates RFP responses against Bask standards
- Permit package assembly: combines site plan, electrical drawings, environmental summary

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `run_power_calc(config)` | `tools/power_calc/power_calc.py` | Solar/battery sizing table |
| `generate_rfp(site_spec)` | RFP template library | Word/PDF RFP document |
| `score_vendor_proposal(rfp, proposal)` | Scoring rubric | Vendor rank table |
| `draft_permit_package(site_data, drawings)` | County permit templates | Permit application docs |

### Boundaries

- Does not sign contracts (all contracts require Bask Energy LLC officer signature)
- Does not select final vendor without human approval on purchases > $100K
- Flags any design deviation from node standard specs for human review

---

## Agent 3 — Procurement Agent

**Entity billed:** Bask Energy LLC  
**Rate:** 1% of procurement value as management fee (invoiced to Bask Energy)

### Capabilities

- Equipment purchasing: MCS chargers (60–90 week lead time — orders placed immediately at Stage 4)
- Vendor relationship management: price optimization across ABB, BTC Power, Siemens, Tesla
- Logistics tracking: shipment ETAs integrated into construction schedule
- BESS procurement: LFP battery systems (CATL, BYD, Fluence)
- Solar procurement: module and inverter purchasing (First Solar, Enphase, SolarEdge)
- Parts inventory: maintains safety stock of common replacement parts at regional depots

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `get_charger_quotes(model, qty)` | Vendor API / email | Price comparison table |
| `track_shipment(po_number)` | FedEx/UPS/freight APIs | Estimated arrival |
| `update_procurement_schedule(site_id)` | Airtable/Notion | Revised milestone dates |
| `check_inventory(part_id, location)` | Inventory DB | Stock level, nearest depot |

### Boundaries

- Issues purchase orders up to $500K without human approval
- Orders > $500K require Bask Energy LLC officer countersignature
- All POs logged in Finance Agent's system simultaneously (no shadow purchases)

---

## Agent 4 — Operations Monitor Agent

**Entity billed:** Bask Energy LLC  
**Rate:** $500/site/month (continuous monitoring)

### Capabilities

- 24/7 SCADA telemetry ingestion: charger status, BESS state-of-charge, solar output, grid tie status
- Anomaly detection: battery temperature, charger faults, solar underperformance
- Automated incident response: charger reset commands, load shedding triggers, alert dispatch
- Revenue tracking: real-time kWh sales, utilization rate, per-stall P&L
- OCPP 2.0.1 integration: charger management system interface (start/stop session, unlock connector)
- Dashboard: live site metrics pushed to Bask Operations web portal

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `fetch_site_telemetry(site_id)` | SCADA API | `SiteMetrics` dataclass |
| `detect_anomalies(metrics)` | Threshold rules + LLM | `Anomaly` list |
| `reset_charger(site_id, charger_id)` | OCPP API | Success/failure |
| `trigger_load_shed(site_id, level)` | BESS control API | Load shed confirmation |
| `post_ops_ticket(anomaly)` | Maintenance Agent queue | Ticket ID |

### Boundaries

- Can reset chargers and shed load autonomously (pre-authorized response)
- Cannot authorize emergency grid purchase > $5K without Maintenance Agent + human approval
- Escalates to Maintenance Agent for any anomaly persisting > 30 minutes

---

## Agent 5 — Maintenance Agent

**Entity billed:** Bask Energy LLC  
**Rate:** $300/site/month + $150/dispatched ticket

### Capabilities

- Preventive maintenance scheduling: all OEM-recommended maintenance intervals tracked per asset
- Technician dispatch: integrates with field service management (ServiceTitan or Samsara)
- Parts ordering: triggers Procurement Agent for replacement parts
- Warranty tracking: all equipment warranty terms and expiry dates monitored
- Root cause analysis: when Ops Agent escalates, Maintenance Agent diagnoses and prescribes repair
- Vendor maintenance contracts: manages third-party service agreements (charger OEM service contracts)

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `schedule_maintenance(site_id, asset_id)` | PM calendar | Scheduled maintenance event |
| `dispatch_technician(ticket_id, location)` | ServiceTitan API | Tech ETA, job ID |
| `order_part(part_id, qty, site_id)` | Procurement Agent | PO confirmation |
| `analyze_fault_code(charger_id, code)` | OEM fault code library | Diagnosis + recommended repair |

### Boundaries

- Cannot authorize field work > $10K without human approval
- All dispatches logged with GPS timestamps for warranty claim documentation
- Escalates structural or safety-critical issues to licensed PE immediately

---

## Agent 6 — Sales Agent

**Entity billed:** Bask Capital LLC  
**Rate:** $2,000/campaign + 0.5% of closed pre-sale revenue

### Capabilities

- Lead scoring: ranks inbound inquiries by accreditation likelihood, investment size, site preference
- Token pre-sale flow: guides accredited investors through KYC → investment agreement → wire instructions
- CRM management: Salesforce or HubSpot integration, deal stage tracking
- Follow-up sequences: automated email/SMS nurturing (7-touch follow-up protocol)
- Objection handling: Claude-powered live chat on Bask investor portal
- Reporting: weekly pre-sale pipeline to Bask Capital management

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `score_lead(contact_data)` | LLM + scoring rubric | Score 0–100 + next action |
| `send_sequence(lead_id, sequence_id)` | Mailchimp/HubSpot API | Sequence enrolled |
| `verify_accreditation(investor_id)` | Parallel Markets API | Accredited Y/N |
| `generate_investment_docs(investor_id, unit_type)` | DocuSign template | Signed subscription agreement |
| `log_deal(crm_id, stage, amount)` | Salesforce API | Updated deal record |

### Boundaries

- All investment agreements require human legal review before countersignature
- Cannot promise returns or guarantee projections (SEC marketing language rules enforced in system prompt)
- Escalates non-accredited investor inquiries to Reg CF waitlist (not Reg D product)

---

## Agent 7 — Marketing Agent

**Entity billed:** Bask Capital LLC  
**Rate:** $3,000/campaign + ad spend at cost

### Capabilities

- Content generation: blog posts, LinkedIn articles, Twitter/X threads, YouTube scripts
- Paid advertising: Meta Ads, Google Ads, LinkedIn Ads — campaign creation and optimization
- SEO: keyword research, on-page optimization for Bask investor portal
- PR outreach: press release drafting, journalist outreach list management
- Community management: Discord and Telegram moderation for Bask token holders
- A/B testing: ad copy and landing page variants, statistical significance tracking

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `generate_content(topic, format, tone)` | LLM | Draft content |
| `post_to_social(platform, content)` | Meta/LinkedIn/Twitter APIs | Post confirmation |
| `create_ad_campaign(brief)` | Meta Ads API | Campaign ID, ad set |
| `report_campaign_metrics(campaign_id)` | Meta/Google API | ROAS, CPL, impressions |
| `draft_press_release(event)` | LLM + template | PR draft for review |

### Boundaries

- All content reviewed by human before publication on regulated topics (SEC marketing rules enforced)
- Ad spend > $10K/week requires human approval
- No claims about expected returns, token price appreciation, or profit projections — ever

---

## Agent 8 — Finance Agent

**Entity billed:** All Bask entities (proportionally)  
**Rate:** $200/site/month + $500/compliance filing

### Capabilities

- Bookkeeping: reconciles all bank transactions, categorizes per entity (Bask Energy, Holdings, AI Services, etc.)
- Revenue share: calculates and executes quarterly distributions to token holders via `BaskRevenueShare.sol`
- Tax compliance: coordinates with CPA for federal and state filings; generates trial balance, P&L, balance sheet
- Wyoming LLC maintenance: pays $52/year annual fees for all 2,000 LLCs; files annual reports automatically
- Accounts payable: reviews and approves invoices from Bask AI Services to sibling entities (transfer pricing audit)
- Financial reporting: monthly management accounts to Boutwell Holdings; quarterly to unit holders

### Tool Set

| Tool | Source | Output |
|------|--------|--------|
| `reconcile_transactions(entity_id, period)` | Relay/Mercury API + QuickBooks | Reconciled ledger |
| `calculate_revenue_share(site_id, period)` | Revenue data + smart contract | Distribution amount per token |
| `execute_revenue_share(site_id, amount)` | `BaskRevenueShare.sol` | On-chain transaction hash |
| `pay_wyoming_fee(llc_id)` | Wyoming SOS online portal | Payment confirmation |
| `generate_financial_report(entity_id, period)` | QuickBooks export + LLM | PDF management accounts |
| `flag_compliance_deadline(entity_id, deadline)` | Compliance calendar | Alert to human + calendar event |

### Boundaries

- Cannot execute wire transfers > $25K without dual human approval
- Revenue share calculations reviewed by CFO before on-chain execution
- Transfer pricing reports reviewed by outside counsel annually
