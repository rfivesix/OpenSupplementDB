# Research Documentation: Taurine (`taurine`)

- **Search & verification date:** `2026-12-11`
- **Authorship & review status:** AI-assisted evidence synthesis (`ai_generated_source`). Not a systematic review and not human clinically/legally peer-reviewed.

## 1. Search Strategy & Selection Decisions
- **Databases queried (`2026-12-11`):** NCBI PubMed & PMC, CrossRef REST API, PubChem (`CID 1123`), EFSA Journal (`2009.935`, `2009.1260`, `2011.2035`), WADA 2026, and GNBF 2026.
- **Included sources:** Isolated-taurine sports systematic reviews and meta-analyses (`kurtz-2021`, `waldron-2018-taurine-endurance`, `chen-2021`, `deng-2025`), caffeine-taurine co-supplementation and primary RCTs (`he-2026`, `ozan-2022`, `buzdagli-2023`), cardiometabolic/aging syntheses (`waldron-2018-taurine-bp`, `nie-2026`, `santulli-2023`), energy-drink confounding and safety reviews (`jagim-2023-issn-energy-drinks`, `dobrek-2025-energy-drink-ae`), and EFSA safety and claim-rejection opinions (`efsa-2009-taurine-safety`, `efsa-2009-taurine-claims`, `efsa-2011-taurine-claims`).

## 2. Modeling & Quantity-Basis Decisions
- Modeled as `taurine` (`tracking.basis.kind: "substance"`, `units: ["mg", "g"]`, `related_ids: ["caffeine"]`) so users track isolated taurine mass rather than multi-ingredient energy-drink liquid volumes where caffeine (~80–300 mg) and carbohydrate confound both performance and adverse events (`jagim-2023`, `he-2026`).
- Automatic `recommendations` **omitted**: `deng-2025-taurine-acute-meta` rated GRADE certainty low-to-very-low with null-crossing prediction intervals and no dose-response across 1–6 g, `kurtz-2021` found findings insufficient for firm efficacy conclusions, EU Article 13(1) performance/fatigue/cardiac/cognition health claims were rejected (`efsa-2009/2011`), and medical caution applies alongside lithium/antihypertensives.

## 3. Peer Review, COI & Inaccessible Texts
- **Open peer review verified (HTTP 200):** MDPI `/review_report` pages were directly inspected for `he-2026-caffeine-taurine-meta`, `ozan-2022-taurine-boxers`, and `santulli-2023-taurine-aging`.
- **Inaccessible publisher full texts:** `waldron-2018-taurine-endurance`, `waldron-2018-taurine-bp` (Newcastle green OA records indexed), `deng-2025-taurine-acute-meta`, and `nie-2026-taurine-cardiometabolic` were behind publisher paywalls and evaluated via verified PubMed abstracts and CrossRef records.
