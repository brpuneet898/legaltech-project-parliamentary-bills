# Sprint 2 — AI-assisted preliminary screening (13 December 2026)

## Scope and reproducibility

The supplied ZIP contains the frozen 100-row sample, page-text packets for 99 available records, keyword navigation extracts and the prior empty report. It contains no original PDFs. No new scraping, external source acquisition or independent legal annotation was performed. The original sample IDs/order, local paths and declared PDF hashes are unchanged. The sample design is the downloaded-metadata candidate frame (4,732 rows), seed 20261213; it is not an identity-verified population roster. The uploaded packets allow document-header and clause screening, not independent verification of PDF bytes or authoritative introduction records.

## Screening inventory

| Mutually exclusive triage status | Count |
|---|---:|
| Draft positive | 2 |
| Draft negative | 30 |
| Other clause candidate | 8 |
| Pending full review | 43 |
| Scan-only | 7 |
| Partial text, visual review | 3 |
| Enacted version mismatch | 3 |
| Metadata discrepancy | 3 |
| Missing | 1 |
| Total | 100 |

The extraction script flagged 12 PDFs for visual review, including two rows with draft negative annotations (14 and 73), in addition to the seven scan-only and three partial-text triage rows. None of the draft labels is an independently validated reference. The draft negative subset was not randomly selected within the sample: it reflects readable shorter texts and review feasibility. Do not compute a population prevalence or Wilson CI from the 32 drafts. Do not code unresolved rows as NO. Two positive candidates in the fixed draw are not an estimated prevalence of 2%.

## Positive clause candidates

### 17 — Mines and Minerals (Development and Regulation) Amendment Bill, 2015

Bill No. 18 of 2015; printed as introduced in Lok Sabha; packet `017_` (see review CSV for record ID and source hash). Clause 13 proposes s12A(3), PDF p8: if previous approval for transfer is not conveyed within 90 days from receipt of notice, the State Government is construed to have no objection. The route is limited by s12A(1), eligibility and auction-only conditions in s12A(2)–(6); timely written disapproval and other transfer conditions matter. This is a deemed-no-objection mechanism, not a filed appeal. 

Clause 20 substitutes s30, PDF pp10–11: the Central Government may act on its own motion or on an aggrieved party's application within prescribed time. Subsection (b) expressly states: “where no such order has been made by the State Government or other authority in exercise of the powers conferred on it by or under this Act with respect to any mineral other than a minor mineral within the time prescribed therefor, pass such order as it may think fit and appropriate in the circumstances”. Hearing/representation must be offered before an order under (b). This is express revision against inaction; prescribed time is not supplied by the provision. Do not label revision an appeal simply because it has remedial effect. Full operative coverage still pending.

### 20 — Trade Marks (Amendment) Bill, 2007

Bill No. 65 of 2007; printed “TO BE INTRODUCED IN LOK SABHA”; packet `020_`. Clause 4, proposed s36E(5), PDF pp3–4: qualifying unopposed international registration, opposition period expired, notice of acceptance to International Bureau within 18 months of receipt of advice. Exact operative text includes “in case the Registrar fails to notify the International Bureau, it shall be deemed that the protection has been extended to the trade mark.” Deemed extension of protection, not a filed appeal. Proposed s36E(7) incorporates remedies available to domestic applicants where registration has not resulted. The secondary endpoint remains UNKNOWN until the external dependency is resolved. Calendar-month deadline cannot be converted into integer days without extra assumptions.

## Missing categories

Category C (order-conditioned appeal) has clause-level candidates:

- 12, National Sports Ethics Commission Bill, 2016, cl13(1)–(3), PDF p5: appeal against noninterlocutory order, within 30 days of decision; sufficient-cause late-filing discretion is NOT category E (extension of decision/appeal-opening clock).
- 51, DNA Technology (Use and Application) Regulation Bill, 2018, cl16, pp11–12: appeal against rejection, suspension or revocation order. Cl13(1) second proviso allows previously functioning laboratories to continue testing after applying until the Board decides; cl14(1) specifies 90 days using permissive wording. Interim continuation is a possible scope-boundary candidate, not automatically a missed-deadline remedy. 
- 76, Turmeric Board Bill, 2017, cl10(1)–(4), p7: appeal against cl9 order; copy of order required; filing period prescribed and late-filing exception. 

These establish order-conditioned routes in the extracted proposed texts, subject to official identity/coverage verification. No strict category A (deemed refusal plus express appeal), D (unbounded acknowledgement anchor plus express appeal), or E (decision/appeal-opening extension) has been established. Do not count deemed approval as category A. Targeted case-finding is separate from sample prevalence.

## Additional provenance findings

- 5: expected Intangible Cultural Heritage (Protection, Preservation and Promotion) Bill, 2015; actual Citizenship (Amendment) Act, 2015 (Act No. 1 of 2015).
- 23: expected Rajiv Gandhi National Aviation University Bill, 2013; actual Rajiv Gandhi National Aviation University Act, 2013 (Act No. 26 of 2013). The Act contains a silence-triggered referral mechanism (PDF p9, statute 12(4)), but cannot count as the introduced-bill result.
- 85: expected Sportspersons (Welfare) Bill, 2017; actual Appropriation Act, 2018 (Act No. 11 of 2018).
- 29 and 57: metadata year 2019 versus printed 2017 bill (numbers 203 and 166 respectively). These may reflect cataloguing by later year, not conclusively a wrong bill. 60: printed 2014 title versus 2016 in clause 1 and bill number. Reconcile with an authoritative record before accepting identity.
- 35: Employees' Provident Funds and Miscellaneous Provisions (Amendment) Bill, 2012 — missing local file.

## Statistical status and decision

No row is marked VERIFIED: original PDF bytes and independent authoritative records were not available in the ZIP. `python -m src.sprint2 report` will correctly retain 100 unresolved on both endpoints until the strict gates are fulfilled. No valid prevalence or Wilson interval yet; unresolved bounds remain 0–100%. This is a real feasibility advance in finding candidate remedies and quantifying provenance issues, not a population-level GO decision. The broad endpoint (deeming/revision/escalation) and the narrower statutory appeal endpoint remain distinct. HOLD pending the required full review. No expansion or expert recruitment.
