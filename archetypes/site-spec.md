---
title: "Site Specification: {{ replace .Name "-" " " | title }}"
date: {{ .Date }}
site_id: ""
status: "prospecting"
node_size: "standard"
location: ""
coordinates: ""
phase: 1
mermaid: true
draft: true
---

## Site Overview

| Field | Value |
|-------|-------|
| Site ID | |
| Node Size | |
| Location | |
| Phase | 1 |
| Status | Prospecting |

## Power Configuration

| Component | Spec |
|-----------|------|
| MCS Chargers | |
| Rapid DC Chargers | |
| Level 2 Chargers | |
| Data Center Racks | |
| Battery Storage | |
| Solar Array | |

## Financial Summary

| Metric | Value |
|--------|-------|
| Land Cost | |
| Total CapEx | |
| Pre-Sale Target | |
| Annual Revenue (target) | |
| Break-even (months) | |

## Site Layout

{{< mermaid >}}
graph LR
    A[Entrance] --> B[MCS Bay]
    B --> C[Rapid DC Bay]
    C --> D[Level 2 Bay]
    D --> E[Battery Storage]
    E --> F[Solar Array]
{{< /mermaid >}}

## Notes

