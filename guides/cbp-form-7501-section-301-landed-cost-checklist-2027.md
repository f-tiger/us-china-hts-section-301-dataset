# CBP Form 7501 & Section 301 China→US Landed-Cost Checklist (2027-Q1 Edition)

> Prepared from **SourceRadar** ([source.agiscorecard.com](https://source.agiscorecard.com/landed-cost?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot)) public CC-BY-4.0 dataset release `2026-W53` (`datasets/duty-stack.json`, `datasets/s301-ladder.json`, `datasets/recalls.json`, `datasets/sample-2026-W53.csv`).
> **Disclaimer:** Not customs, legal, or tax advice. Importers of record must confirm final HTS classification, exclusions, and fiscal-year fee floors directly against CBP/USITC schedules.

---

## Why 2027-Q1 Margin Spreadsheets Break

Four pre-2026 landed-cost assumptions in legacy Amazon FBA / TikTok Shop templates are **officially dead or superseded** (see [`datasets/duty-stack.json`](../datasets/duty-stack.json)):

| Legacy Claim | Current Status | Official Reference |
| --- | --- | --- |
| `$800` Section 321 *de minimis* exemption still applies to small parcels | **Suspended indefinitely** (`2026-06-24`) across postal and all other modes | [Federal Register 2026-12670](https://www.federalregister.gov/documents/2026/06/24/2026-12670/indefinite-suspension-of-the-de-minimis-exemption-for-merchandise-arriving-through-all-modes-other) |
| Temporary `$80–$200` postal flat duty option | **Expired** (`2026-02-28`); postal parcels assessed *ad valorem* | [Federal Register 2026-12669](https://regulations.justia.com/regulations/fedreg/2026/06/24/2026-12669.html) |
| `54%` *ad valorem* or `$100` courier flat duty under IEEPA | **Struck down** (`2026-02-20`) | [WilmerHale Alert (Supreme Court IEEPA ruling)](https://www.wilmerhale.com/en/insights/client-alerts/20260220-supreme-court-strikes-down-ieepa-tariffs-what-now) |
| "Reciprocal" baseline IEEPA tariffs | **Struck down** (`2026-02-20`) in *Learning Resources, Inc. v. Trump* | [CRS LSB11398](https://www.congress.gov/crs-product/LSB11398) |

---

## Step-by-Step CBP Form 7501 Line-Item Reconciliation

Before locking a Q1 2027 PO or paying a freight forwarder quote, verify all **6 CBP 7501 fields** line by line:

1. **Entered Value (Box 32 / Invoice Basis)**: Verify FOB unit price × quantity matches commercial invoice, plus any dutiable assists/molds.
2. **Column 1 General MFN HTS8 Rate (Box 29/33)**: Confirm exact 8-digit/10-digit subheading via [hts.usitc.gov](https://hts.usitc.gov/) — e.g., `8210.00.00` (3.7% MFN) vs. `9019.10.60` (Free MFN) vs. `6204.59.30` (16% MFN).
3. **Chapter 99 Section 301 Additional Duty (List 1–4A / Escalated Tiers)**: Check [`datasets/s301-ladder.json`](../datasets/s301-ladder.json) (`77` official USITC Chapter 99 subchapter III headings spanning `7.5%, 10%, 15%, 25%, 50%, 100%`). Always confirm both heading and exclusion expiry date.
4. **Merchandise Processing Fee (MPF)**: `0.3464%` *ad valorem* on goods value, subject to CBP's annual minimum/maximum (`$33` floor used as placeholder in `datasets/duty-stack.json` — verify current FY min/max with CBP).
5. **Harbor Maintenance Fee (HMF)**: `0.125%` *ad valorem* on **ocean entries only** (Box 10/39).
6. **CPSC / Consumer Product Safety Recall Check**: Cross-check category recall hits in [`datasets/recalls.json`](../datasets/recalls.json) (e.g., `cable-powerbank`: 6 hits, `hair-dryer`: 3 hits, `robot-pet`: 3 hits, `smart-plug`: 2 hits in the 365-day window since `2025-12-21`) before committing Q1 inventory deposits.

---

## Verified 2026-W53 Margin Stress Examples (`sample-2026-W53.csv`)

| SKU | Candidate HTS8 | MFN | Est. Total Tariff % | Worst-Case Landed | US Retail Band | Multiple | Interactive Breakdown |
| --- | :---: | :---: | :---: | ---: | :---: | ---: | --- |
| `veg-chopper` | `8210.00.00` | 3.7% | 33% | $5.92 | $25–$35 | 4.22x | [Open Calculator](https://source.agiscorecard.com/hts/veg-chopper?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot) |
| `heatless-curler` | `9615.90.60` | 11% | 38% | $3.01 | $12–$25 | 3.99x | [Open Calculator](https://source.agiscorecard.com/hts/heatless-curler?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot) |
| `massage-gun` | `9019.10.60` | Free | 33% | $9.98 | $30–$100 | 3.01x | [Open Calculator](https://source.agiscorecard.com/hts/massage-gun?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot) |
| `walking-pad` | `9506.91.00` | 4.6% | 33% | $162.63 | $199–$299 | 1.22x | [Open Calculator](https://source.agiscorecard.com/hts/walking-pad?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot) |
| `mamian-skirt` | `6204.59.30` | 16% | 40% | $17.40 | $20–$60 | 1.15x | [Open Calculator](https://source.agiscorecard.com/hts/mamian-skirt?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot) |

---

## Live Calculators, Bulk Audit & Next Steps

- **Free Landed-Cost Calculator (no signup):** [source.agiscorecard.com/landed-cost](https://source.agiscorecard.com/landed-cost?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot)
- **31 Live Category HTS8 Teardowns:** [source.agiscorecard.com/hts](https://source.agiscorecard.com/hts?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot)
- **Google Sheets `=AI()` 3,000-SKU Bulk Triage CSV:** [`../templates/google-sheets/hts-section-301-ai-audit-3000.csv`](../templates/google-sheets/hts-section-301-ai-audit-3000.csv)
- **Weekly Full 31-SKU Margin Pack (`$29`) / 50-SKU TradeTwin Pack (`$39`):** [source.agiscorecard.com/packs](https://source.agiscorecard.com/packs?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot) *(also check instant `$9.90` single-report tripwire options on `/landed-cost`)*
- **Keyless MCP Server (12 tools for Claude / Cursor / Codex):** [source.agiscorecard.com/mcp](https://source.agiscorecard.com/mcp?utm_source=github&utm_medium=referral&utm_campaign=cbp7501_2027q1_pivot)
