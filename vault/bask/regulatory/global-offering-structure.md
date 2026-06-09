---
aliases:
- Global Token Offering Structure
date: '2026-05-20'
tags:
- bask
- regulatory
title: Global Token Offering Structure
---


## Entity Structure

```mermaid
graph LR
    BTech["Bask Tech LLC\n(Delaware — IP owner)"]
    BCapital["Bask Capital LLC\n(Delaware — US issuer)"]
    Cayman["Bask Power Tokens\nInternational Ltd\n(Cayman Islands — global issuer)"]
    Singapore["Bask Asia Pte Ltd\n(Singapore — APAC distribution)"]
    Dubai["Bask MENA FZCO\n(Dubai DIFC — MENA distribution)"]

    BTech -->|IP license| BCapital
    BTech -->|IP license| Cayman
    Cayman -->|sub-distribution| Singapore
    Cayman -->|sub-distribution| Dubai

    BCapital -->|Reg D 506c| US["US Accredited Investors"]
    Cayman -->|Reg S safe harbor| EU["EU Investors\n(MiCA whitepaper)"]
    Cayman -->|Reg S safe harbor| UK["UK Investors\n(FCA registration)"]
    Singapore -->|MAS DPT exemption| APAC["Asia-Pacific Investors"]
    Dubai -->|VARA license| MENA["MENA Investors"]
```

## Reg S Safe Harbor (Non-US Buyers)

**Requirements for offshore sales to qualify for Reg S:**
1. Transaction occurs outside the US (buyer is outside the US at time of purchase)
2. Buyer certifies as non-US person (Regulation S definition: any natural person resident outside the US; any entity organized under foreign law)
3. No "directed selling efforts" into the US by Cayman entity (no US-targeted advertising for Cayman issuance)
4. Cayman entity does not file Form D or take any SEC-registration actions

**Offshore holding period:** 1 year before a non-US buyer may resell to a US person. After 1 year, may resell only to accredited US investors under Rule 144A or in a registered transaction.

## EU — MiCA (Effective December 2024)

**Step-by-step for Bask Charge Token under MiCA:**
1. Classify token: utility token (no capital-markets features, no revenue share in Product A)
2. Select home EU member state: **Lithuania** (Bank of Lithuania — fastest approvals, strong tech focus) or **Malta** (MFSA — established crypto regulator)
3. Draft MiCA whitepaper (covers: issuer identity, project description, token rights, risks, technology, environmental impact)
4. File whitepaper with national competent authority; 20-working-day review period
5. Publish whitepaper on website; whitepaper valid for all 27 EU member states (single passport)
6. For Product B (revenue share): seek determination whether it constitutes a "financial instrument" under MiFID II — if so, full EU prospectus required. Consider excluding revenue share from EU offering to stay under MiCA utility regime.

**Timeline:** 3–6 months from counsel engagement to first EU sale

## Singapore (MAS)

- Bask Asia Pte Ltd incorporated in Singapore (fast, cheap: ~$3,000 + 1 week)
- Bask Charge Token (Product A): likely classified as "digital payment token" (DPT) or outside MAS scope if it is a pure utility token for specific services
- No MAS Capital Markets Services (CMS) license required for utility tokens
- For Product B (Power Share): may require CMS license for dealing in capital markets products — evaluate with Singapore counsel
- MAS Fintech Regulatory Sandbox available for novel structures

**Timeline:** Immediate for utility token (no license); 6–12 months if CMS license needed for Product B

## UAE/Dubai (VARA)

- DIFC (Dubai International Financial Centre) incorporation: 0% corporate tax, 100% foreign ownership, English common law, easy banking
- VARA VASP (Virtual Asset Service Provider) license required for token issuance and exchange services
- License cost: ~$40,000 + local legal fees
- Timeline: 3–6 months
- Benefits: 0% corporate tax; MENA hub; gateway to GCC markets (Saudi, UAE, Kuwait, Qatar)

## Canada

- Provincial securities commissions (OSC in Ontario, ASC in Alberta, BCSC in BC)
- No federal crypto securities law as of 2025
- Token offerings to Canadian investors require registration or exemption under provincial securities laws
- Reg S does not provide a direct exemption for Canadian sales — each province has its own exemptions
- Most practical: Accredited investor exemption (similar to US Reg D) in each province
- Timeline: Engage Canadian securities counsel before marketing to Canadians

## Launch Sequence

| Phase | Markets | Timeline | Action |
|-------|---------|---------|--------|
| 1 | US (Reg D) | Month 1 | Form D, counsel opinion, KYC |
| 2 | EU (MiCA) | Month 3–6 | Lithuania filing, whitepaper |
| 3 | Singapore + UAE | Month 4–8 | Pte Ltd incorporation, VARA license |
| 4 | Canada | Month 6–9 | Provincial counsel, accredited investor exemptions |
| 5 | UK | Month 9–12 | FCA registration |
| 6 | Japan, Australia | Year 2 | Complex; full local counsel engagement |
