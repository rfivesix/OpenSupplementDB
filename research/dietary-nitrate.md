# Research Documentation: Dietary Nitrate (`dietary-nitrate`)

- **Search & verification date:** `2026-12-11`
- **Authorship & review status:** AI-assisted evidence synthesis (`ai_generated_source`). Not a systematic review and not human clinically/legally peer-reviewed.

## 1. Search Strategy & Selection Decisions
- **Databases queried (`2026-12-11`):** NCBI PubMed & PMC, CrossRef REST API, PubChem (`CID 943`, `24268`, `24434`), EFSA Journal (`2008.689`, `2017.4787`), WADA 2026, and GNBF 2026.
- **Included sources:** 2025 umbrella review of 20 meta-analyses (`poon-2025-nitrate-umbrella`), 80-trial crossover meta-analysis (`senefeld-2020-nitrate-meta`), 2026 resistance-exercise 3-level meta-analysis (`lin-2026-nitrate-resistance`), IPD muscle-power meta-analysis (`coggan-2021-nitrate-power`), explosive-effort and strength reviews (`tan-2022-nitrate-explosive`, `anderson-2022-nitrate-strength` + clarification `martin-olmedo-2023-nitrate-clarification`), Delphi consensus (`shannon-2022-nitrate-consensus`), 4 oral-microbiome/mouthwash studies (`govoni-2008`, `kapil-2013`, `woessner-2016`, `blot-2021`), 3 analytical product-variability surveys (`gallardo-2019`, `brzezinska-rojek-2023`, `bescos-2023`), and EFSA ADI assessments (`efsa-2008`, `efsa-2017`). Excluded COPD-only and pregnancy-only clinical syntheses.

## 2. Modeling & Quantity-Basis Decisions
- Modeled as `dietary-nitrate` with `tracking.basis.kind: "active_ingredient"` (`NO3-`, units `["mg"]`, noting `1 mmol = 62.005 mg`) rather than unstandardized beetroot powder mass, driven by `gallardo-2019-beetroot-variability` (~50-fold inter-product range, 30% lot CV), `brzezinska-rojek-2023-beetroot-supplements` (low/unlabeled nitrate in capsules), and `bescos-2023-beetroot-storage` (seasonal and room-temperature degradation).
- Automatic `recommendations` **omitted**: typical sports doses (`~372–992 mg NO3-`) exceed EFSA's `3.7 mg/kg bw/day` chronic ADI (`~259 mg/day` at 70 kg), benefits fade above `VO2max >= 65 mL/kg/min` (`senefeld-2020`) and remain inconclusive in female-only trials, and PDE5i/hypotension/salt-overdose risks require unreviewed individual assessment.

## 3. Sponsorship, Clarifications, Peer Review & Inaccessible Texts
- **COI & clarification:** Multiple `shannon-2022-nitrate-consensus` panelists received beetroot/nitrate product donations or food/beverage industry grants; `poon-2025-nitrate-umbrella`, `lin-2026-nitrate-resistance`, and `coggan-2021-nitrate-power` reported public or no external funding and no competing interests. Linked `anderson-2022-nitrate-strength` with its 2023 clarification `martin-olmedo-2023-nitrate-clarification`.
- **Inaccessible texts / peer review:** `anderson-2022-nitrate-strength`, `martin-olmedo-2023-nitrate-clarification`, `govoni-2008-mouthwash-nitrite`, and `woessner-2016-mouthwash-strength` are publisher-paywalled (abstracts and CrossRef verified); MDPI `/review_report` returned 404 for `tan-2022` and `brzezinska-rojek-2023`.
