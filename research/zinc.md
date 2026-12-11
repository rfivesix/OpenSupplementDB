# Research Documentation: Zinc (`zinc`)

- **Search & verification date:** `2026-12-11`
- **Authorship & review status:** AI-assisted evidence synthesis (`ai_generated_source`). Not a systematic review and not human clinically/legally peer-reviewed.

## 1. Search Strategy & Selection Decisions
- **Databases queried (`2026-12-11`):** NCBI PubMed & PMC, CrossRef REST API, PubChem PUG REST API (`CID 23994` elemental Zn + salts `3007857`, `11023`, `151910`, `9904746`, `443445`), EC SCF 2003 PDF (`out177_en.pdf`, HTTP 200), EFSA `2014.3844`, IOM 2001 (`10.17226/10026`), NIH ODS Zinc Fact Sheet, EU Reg. 432/2012, WADA 2026, and GNBF 2026.
- **Included sources:** Authoritative nutrient DRVs and ULs (`nih-ods-zinc`, `iom-2001-zinc-dri`, `efsa-2014-zinc-drv`, `scf-2003-zinc-ul`), endocrine deficiency/repletion vs. replete athlete RCTs (`prasad-1996`, `te-2023`, `koehler-2009`, `wilborn-2004`), Cochrane common-cold synthesis (`nault-2024`), salt absorption trials (`wegmuller-2014` double-isotope gold standard, `gandia-2007`, `barrie-1987`), and iatrogenic copper-deficiency cohorts (`duncan-2015`, `duncan-2023`).

## 2. Modeling & Quantity-Basis Decisions
- Modeled as a single mineral entry `zinc` (`tracking.basis.kind: "elemental"`, `units: ["mg"]`) documenting all major chemical salt forms (`oxide ~80.3%`, `citrate ~31–34%`, `bisglycinate ~20–30.6%`, `picolinate ~21.1%`, `gluconate ~12.8–14.4%`) and all 6 verified PubChem CIDs in `external_ids`, preventing 5- to 6-fold salt-weight vs. elemental-zinc dosing errors.
- Automatic `recommendations` **omitted**: background dietary intake varies substantially (~8–16 mg/day requirement), chronic ULs diverge sharply by jurisdiction (**25 mg/day EU SCF** vs. **40 mg/day US IOM** from all sources), chronic intakes >=40–50 mg/day risk irreversible copper-deficiency anemia/neutropenia/myeloneuropathy, and antibiotic/penicillamine chelation interactions require individual screening.

## 3. Sponsorship, Peer Review & Inaccessible Texts
- **COI note:** `wilborn-2004-zma-training` was funded by supplement company Cytodyne yet reported strictly null testosterone, body-composition, and strength effects for ZMA.
- **Inaccessible / automated-blocked endpoints:** Paywalled publisher full texts verified via PubMed abstracts/CrossRef metadata for `te-2023`, `prasad-1996`, `koehler-2009`, `gandia-2007`, `barrie-1987`, `duncan-2015`, and `iom-2001` (`403`/Unpaywall `closed`). Automated CLI requests to `ods.od.nih.gov` returned HTTP 403 (verified via web search) and EU SCF `out177_en.pdf` returned HTTP 200 directly.
